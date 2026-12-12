"""6단계 · EPI Suite 물성 조회 (반자동)

EPI Suite 는 웹(https://episuite.dev)에서 CAS 번호나 이름으로만 찾을 수 있고 SMILES 를 받지 않는다.
일괄 조회 수단이 없으므로 이 스크립트는 두 가지만 한다.

  --template : 경로에 나오는 모든 물질의 조회표를 만든다 (사람이 채운다)
  (기본)     : 채워진 조회표를 읽어 experiment/<표적키>/episuite.json 으로 정리한다

CAS 번호를 스크립트가 적어 넣지 않는다. 틀린 CAS 는 엉뚱한 물질의 끓는점·녹는점을 가져오는데,
그 값이 맞는지 보고서만 봐서는 알 수 없기 때문이다. 사람이 확인해 채운다.

조회표 열
  step, role, name_en, smiles, inchikey   스크립트가 채운다
  cas                                     사람이 채운다 (PubChem 에서 SMILES 로 찾으면 나온다)
  mp_C, bp_C                              EPI Suite 에서 읽은 녹는점·끓는점 (섭씨)
  mp_source, bp_source                    experimental 또는 estimated. 어느 모델인지도 적는다
  note                                    특이사항

읽는 규칙 (수업 w3-1 / w13 4.2)
  - 실험값이 있으면 추정값보다 우선한다. 어느 쪽인지 반드시 남긴다.
  - 반응 온도가 녹는점보다 낮으면 그 물질은 고체, 끓는점보다 높으면 기체다.
  - 반응 온도는 조건 모델(ASKCOS)의 temperature 에서 가져온다.

사용:
  python s6_episuite.py <표적키> --template
  python s6_episuite.py <표적키>
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    append_manifest,
    load_targets,
    read_json,
    rel,
    run_record,
    target_dir,
    write_json,
)

COLUMNS = [
    "step", "role", "name_en", "smiles", "inchikey",
    "cas", "mp_C", "bp_C", "mp_source", "bp_source", "note",
]


def inchikey(smiles: str) -> str:
    from rdkit import Chem

    m = Chem.MolFromSmiles(smiles)
    return Chem.MolToInchiKey(m) if m is not None else ""


def collect_molecules(target_key: str) -> list[dict]:
    targets = load_targets()
    out = target_dir(target_key)
    route = read_json(out / "route_reactions.json")

    rows: list[dict] = []
    seen: set[str] = set()

    def add(step, role, smiles, name=""):
        from rdkit import Chem

        m = Chem.MolFromSmiles(smiles)
        can = Chem.MolToSmiles(m) if m else smiles
        if can in seen:
            return
        seen.add(can)
        rows.append({
            "step": step, "role": role, "name_en": name, "smiles": can,
            "inchikey": inchikey(can), "cas": "", "mp_C": "", "bp_C": "",
            "mp_source": "", "bp_source": "", "note": "",
        })

    for s in route["steps"]:
        for i, r in enumerate(s["reactants"], 1):
            add(s["forward_step"], f"reactant{i}", r)
        add(s["forward_step"], "product", s["product"])
    t = targets[target_key]
    add("target", "target", t["smiles"], t["name_en"])
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key")
    ap.add_argument("--template", action="store_true", help="조회표를 만든다")
    args = ap.parse_args()

    out = target_dir(args.target_key)
    route_file = out / "route_reactions.json"
    if not route_file.exists():
        print(f"중단: 경로 파일이 없다: {rel(route_file)}. s1_route.py 를 먼저 돌린다.", file=sys.stderr)
        return 1
    sheet = out / "episuite_lookup.csv"

    if args.template:
        rows = collect_molecules(args.target_key)
        if sheet.exists():
            print(f"중단: {rel(sheet)} 가 이미 있다. 덮어쓰지 않는다. 지우고 다시 만들거나 그대로 쓴다.",
                  file=sys.stderr)
            return 1
        with sheet.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
        print(f"조회표를 만들었다: {rel(sheet)} ({len(rows)}개 물질)")
        print("episuite.dev 에서 CAS 번호로 찾아 mp_C, bp_C 와 그 출처를 채운 뒤 --template 없이 다시 돌린다.")
        for r in rows:
            print(f"  {str(r['step']):>6} {r['role']:<10} {r['smiles']}")
        return 0

    if not sheet.exists():
        print(f"중단: 조회표가 없다: {rel(sheet)}. 먼저 --template 로 만든다.", file=sys.stderr)
        return 1

    with sheet.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    filled = [r for r in rows if (r.get("mp_C") or "").strip() or (r.get("bp_C") or "").strip()]
    for r in rows:
        for k in ("mp_C", "bp_C"):
            v = (r.get(k) or "").strip()
            r[k] = float(v) if v else None

    # 조건 모델이 낸 반응 온도와 견준다. 조건이 없으면 비교는 건너뛰고 그렇게 적는다.
    cond_file = out / "conditions.json"
    temps: dict = {}
    if cond_file.exists():
        cond = read_json(cond_file)
        for s in cond.get("steps", []):
            c = (s.get("askcos", {}).get("conditions") or [])
            if c and c[0].get("temperature_C") is not None:
                temps[str(s["forward_step"])] = c[0]["temperature_C"]

    for r in rows:
        t = temps.get(str(r["step"]))
        if t is None or (r["mp_C"] is None and r["bp_C"] is None):
            r["state_at_reaction_temperature"] = None
            continue
        if r["mp_C"] is not None and t < r["mp_C"]:
            r["state_at_reaction_temperature"] = f"{t}°C 에서 고체 (녹는점 {r['mp_C']}°C)"
        elif r["bp_C"] is not None and t > r["bp_C"]:
            r["state_at_reaction_temperature"] = f"{t}°C 에서 기체 (끓는점 {r['bp_C']}°C)"
        else:
            r["state_at_reaction_temperature"] = f"{t}°C 에서 액체 또는 용해 상태"

    payload = {
        "target": args.target_key,
        "source": "EPI Suite (https://episuite.dev)",
        "method": "웹에서 CAS 번호로 조회. 일괄 조회 수단이 없어 사람이 확인해 채웠다.",
        "rules": [
            "실험값이 있으면 추정값보다 우선한다. 어느 쪽인지 각 행의 source 열에 적혀 있다.",
            "반응 온도가 녹는점보다 낮으면 고체, 끓는점보다 높으면 기체다.",
            "반응 온도는 ASKCOS 조건의 temperature 에서 가져왔다.",
        ],
        "reaction_temperature_C_by_step": temps or None,
        "temperature_note": None if temps else "조건 예측 결과가 없어 상태 판정을 하지 못했다.",
        "n_molecules": len(rows),
        "n_filled": len(filled),
        "lookup_sheet": rel(sheet),
        "molecules": rows,
    }
    path = write_json(out / "episuite.json", payload)
    append_manifest(
        args.target_key,
        run_record(
            "s6_episuite",
            status="ok" if filled else "failed",
            n_molecules=len(rows),
            n_filled=len(filled),
            error=None if filled else "조회표에 채워진 값이 없다.",
            outputs=[rel(path)],
        ),
    )
    print(f"[{args.target_key}] {len(filled)}/{len(rows)}개 물질에 값이 채워져 있다 · {rel(path)}")
    return 0 if filled else 1


if __name__ == "__main__":
    raise SystemExit(main())
