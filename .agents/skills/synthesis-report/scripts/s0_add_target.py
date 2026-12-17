"""0단계 · 새 물질을 표적으로 등록한다

이 스킬은 물질 정보를 받아 그 물질의 합성 경로를 예측하고 보고서를 쓴다.
그러므로 `targets.json` 에 없는 물질이 들어와도 돌아가야 한다. 이 단계가 그 자리다.

이름이든 SMILES 든 CAS 든 하나만 주면 된다.
PubChem 에 물어 나머지를 채우고, RDKit 으로 구조를 확인한 뒤 `targets.json` 에 더한다.
그 뒤부터는 다른 물질과 똑같이 s1 부터 차례로 돌리면 된다.

지어내지 않는다. PubChem 에서 받지 못한 칸은 비워 두고, 비었다는 사실을 적는다.
보고서는 비어 있는 칸을 '모른다' 로 다루고 넘어간다.

사용:
  python s0_add_target.py --name "aspirin"
  python s0_add_target.py --smiles "CC(=O)Oc1ccccc1C(=O)O" --key aspirin
  python s0_add_target.py --cas 50-78-2
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    SKILL_ROOT,
    append_manifest,
    rel,
    run_record,
)

PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound"

# 고리 이름과 그 고리를 찾는 SMARTS. 보고서 1절이 쓰는 값이다.
RING_SMARTS = {
    "벤젠": "c1ccccc1", "피리딘": "c1ccncc1", "피라졸": "c1cn[nH]c1",
    "이미다졸": "c1cnc[nH]1", "싸이오펜": "c1ccsc1", "퓨란": "c1ccoc1",
    "피페라진": "C1CNCCN1", "피페리딘": "C1CCNCC1", "모르폴린": "C1COCCN1",
    "피롤리딘": "C1CCNC1", "인돌": "c1ccc2[nH]ccc2c1", "나프탈렌": "c1ccc2ccccc2c1",
    "퀴놀린": "c1ccc2ncccc2c1", "트라이아졸": "c1nc[nH]n1", "테트라졸": "c1nnn[nH]1",
    "싸이아졸": "c1cscn1", "옥사졸": "c1cocn1", "피리미딘": "c1cncnc1",
}


# PubChem 이 구조를 돌려주는 칸 이름이 판마다 다르다.
# 예전에는 CanonicalSMILES 였고 지금은 ConnectivitySMILES 로 온다.
# 어느 이름으로 오든 받도록 후보를 늘어놓고 먼저 잡히는 것을 쓴다.
SMILES_KEYS = ("ConnectivitySMILES", "CanonicalSMILES", "SMILES", "IsomericSMILES")


def fetch(url: str, timeout: int = 40):
    req = urllib.request.Request(url, headers={"User-Agent": "synthesis-report-skill/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def pick_smiles(props: dict) -> str:
    for k in SMILES_KEYS:
        if props.get(k):
            return props[k]
    return ""


def resolve_molecule(name: str | None, smiles: str | None, cas: str | None) -> dict:
    """주어진 단서로 PubChem 에서 물질을 찾는다. 받은 것만 적고 나머지는 비워 둔다."""
    found: dict = {"smiles": smiles or "", "name_en": "", "pubchem_cid": "", "cas": cas or ""}

    if smiles:
        key = urllib.parse.quote(smiles, safe="")
        lookup = f"{PUBCHEM}/smiles/{key}"
    elif cas:
        lookup = f"{PUBCHEM}/name/{urllib.parse.quote(cas)}"
    elif name:
        lookup = f"{PUBCHEM}/name/{urllib.parse.quote(name)}"
    else:
        raise MissingResource("--name, --smiles, --cas 중 하나는 줘야 한다.")

    try:
        wanted = ",".join(SMILES_KEYS[:2]) + ",Title,IUPACName"
        props = fetch(lookup + f"/property/{wanted}/JSON")
        p = props["PropertyTable"]["Properties"][0]
        found["pubchem_cid"] = str(p.get("CID", ""))
        found["smiles"] = smiles or pick_smiles(p)
        found["name_en"] = p.get("Title") or p.get("IUPACName") or (name or "")
    except urllib.error.HTTPError as e:
        if not smiles:
            hint = ("이름 철자를 확인하거나 --smiles 로 구조를 직접 준다."
                    if e.code == 404 else
                    "잠시 뒤 다시 돌린다. PubChem 이 요청을 잠시 막았을 수 있다.")
            raise MissingResource(
                f"PubChem 에서 이 물질을 찾지 못했다 (HTTP {e.code}). {hint}"
            ) from e
        found["name_en"] = name or ""
    except Exception as e:
        if not smiles:
            raise MissingResource(f"PubChem 에 연결하지 못했다: {type(e).__name__}") from e

    if found["pubchem_cid"] and not found["cas"]:
        try:
            syn = fetch(f"{PUBCHEM}/cid/{found['pubchem_cid']}/synonyms/JSON")
            names = syn["InformationList"]["Information"][0]["Synonym"]
            cas_list = [s for s in names if re.fullmatch(r"\d{2,7}-\d{2}-\d", s)]
            found["cas"] = cas_list[0] if cas_list else ""
        except Exception:
            pass

    return found


def describe_rings(smiles: str) -> str:
    """구조에 든 고리를 센다. 보고서가 고리 개수를 스스로 헤아리다 틀리는 것을 막는다."""
    try:
        from rdkit import Chem, RDLogger
        RDLogger.DisableLog("rdApp.*")
    except ImportError:
        return ""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return ""
    counts = []
    for label, smarts in RING_SMARTS.items():
        patt = Chem.MolFromSmarts(smarts)
        if patt is None:
            continue
        n = len(mol.GetSubstructMatches(patt, uniquify=True))
        if n:
            counts.append(f"{label} 고리 {n}개")
    total = mol.GetRingInfo().NumRings()
    if not counts:
        return f"고리 {total}개. 이름 붙은 고리는 찾지 못했다."
    return ", ".join(counts) + f". 고리는 모두 {total}개다."


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", help="물질 이름 (영문)")
    ap.add_argument("--smiles", help="구조 (SMILES)")
    ap.add_argument("--cas", help="CAS 번호")
    ap.add_argument("--key", help="표적키. 생략하면 이름에서 만든다")
    ap.add_argument("--role", default="primary", help="primary 또는 contrast")
    ap.add_argument("--why", default="", help="이 물질을 고른 이유")
    args = ap.parse_args()

    try:
        found = resolve_molecule(args.name, args.smiles, args.cas)
    except MissingResource as e:
        print(f"중단: {e}", file=sys.stderr)
        return 1

    if not found["smiles"]:
        print("중단: 구조(SMILES)를 알아내지 못했다. --smiles 로 직접 준다.", file=sys.stderr)
        return 1

    try:
        from rdkit import Chem, RDLogger
        RDLogger.DisableLog("rdApp.*")
        if Chem.MolFromSmiles(found["smiles"]) is None:
            print(f"중단: SMILES 를 읽을 수 없다: {found['smiles']}", file=sys.stderr)
            return 1
    except ImportError:
        print("주의: RDKit 이 없어 구조를 확인하지 못했다.", file=sys.stderr)

    base = args.key or (args.name or found["name_en"] or "target")
    key = re.sub(r"[^a-z0-9_]+", "_", base.lower()).strip("_") or "target"

    path = SKILL_ROOT / "references" / "targets.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if any(t["key"] == key for t in data["targets"]):
        print(f"이미 있는 표적키다: {key}. 그대로 쓰면 된다.")
        return 0

    entry = {
        "key": key,
        "name_ko": "",
        "name_en": found["name_en"],
        "smiles": found["smiles"],
        "pubchem_cid": found["pubchem_cid"],
        "cas": found["cas"],
        "role": args.role,
        "why_selected": args.why or "사용자가 지정한 표적이다. 선정 이유를 따로 받지 않았다.",
        "rings": describe_rings(found["smiles"]),
        "key_bonds": (
            "아직 정해지지 않았다. s1_route.py 가 경로를 찾은 뒤 "
            "route_reactions.json 의 단계별 반응을 보고 적는다."
        ),
        "indication": "",
        "background": "",
        "what_drew_interest": "",
        "added_by": "s0_add_target.py",
        "note": (
            "빈 칸은 PubChem 에서 받지 못했거나 사용자가 주지 않은 것이다. "
            "보고서는 빈 칸을 '모른다' 로 다루고, 지어내지 않는다."
        ),
    }
    data["targets"].append(entry)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    append_manifest(key, run_record("s0_add_target", status="ok",
                                    smiles=found["smiles"], pubchem_cid=found["pubchem_cid"],
                                    outputs=[rel(path)]))

    print(f"표적을 더했다: {key}")
    print(f"  이름   : {found['name_en'] or '(없음)'}")
    print(f"  SMILES : {found['smiles']}")
    print(f"  CID    : {found['pubchem_cid'] or '(없음)'}   CAS: {found['cas'] or '(없음)'}")
    print(f"  고리   : {entry['rings'] or '(세지 못함)'}")
    print()
    print("이제 다른 표적과 똑같이 돌린다:")
    for script in ("s1_route.py", "s2_conditions.py", "s3_yield.py",
                   "s4_depict.py", "s5_mopac.py", "s7_synthex.py"):
        extra = " --iterations 500 --select cn_coupling --seed 42" if script == "s1_route.py" else ""
        extra = " --no-completion" if script == "s7_synthex.py" else extra
        print(f"  python skill/synthesis-report/scripts/{script} {key}{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
