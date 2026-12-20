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
import re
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
    "step", "role", "name_en", "name_ko", "smiles", "inchikey",
    "cas", "mp_C", "bp_C", "mp_source", "bp_source", "note",
]
# name_ko 는 사람이 채운다. 보고서가 쓰는 물질 이름이 여기서만 나오게 하려는 것이다.
# 비워 두면 보고서를 쓰는 모델이 SMILES 를 눈대중으로 읽어 이름을 지어낸다. 실제로
# `Sc1ccccc1Br` 을 '2-브로모싸이오펜' 이라고 적은 회차가 있었다. 황이 고리 안에 든
# 싸이오펜과 고리에 붙은 벤젠싸이올은 다른 물질이고, 그 이름이 보고서 여섯 절에 퍼졌다.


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


EPISUITE_API = "https://episuite.dev/api/submit"


def episuite_query(smiles: str, timeout: int = 180) -> dict:
    """EPI Suite 에 SMILES 를 넣어 녹는점·끓는점·증기압을 받아 온다.

    episuite.dev 는 화면만 자바스크립트로 그릴 뿐, 계산은 공개된 HTTP API 가 한다.
    그 명세는 https://episuite.dev/api 에서 받을 수 있다(OpenAPI 3.0.3, "EPI Suite CLI API").
    SMILES 를 직접 받으므로 CAS 번호를 사람이 옮겨 적을 일이 없다. 옮겨 적다 틀리면
    조용히 다른 물질의 물성이 들어온다.

    응답은 실측값(experimentalValues)과 추정값(estimatedValue)을 나눠서 준다.
    EPI Suite 가 둘 중 무엇을 골랐는지는 selectedValue 와 그 valueType 에 적혀 있다.
    우리가 다시 고르지 않고 그대로 옮긴다.
    """
    import json as _json
    import urllib.error
    import urllib.parse
    import urllib.request

    url = EPISUITE_API + "?" + urllib.parse.urlencode({"smiles": smiles, "modules": "mpbpvp"})
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return _json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise MissingResource(
            f"EPI Suite 가 이 구조를 거절했다 (HTTP {e.code}): {smiles}"
        ) from e
    except Exception as e:
        raise MissingResource(
            f"EPI Suite API 에 연결하지 못했다: {type(e).__name__}\n"
            f"주소: {EPISUITE_API}\n"
            "인터넷 연결을 확인한다. 막혀 있으면 https://episuite.dev 에서 직접 조회해 "
            "조회표의 mp_C, bp_C 칸을 채운 뒤 --enrich 없이 다시 돌린다."
        ) from e


def _pick(block: dict) -> tuple[float | None, str]:
    """EPI Suite 가 고른 값과 그 출처를 꺼낸다. 실측인지 추정인지 함께 돌려준다."""
    if not isinstance(block, dict):
        return None, ""
    sel = block.get("selectedValue") or {}
    value = sel.get("value")
    if value is None:
        return None, ""
    vtype = (sel.get("valueType") or "").upper()
    label = {"EXPERIMENTAL": "실측", "ESTIMATED": "추정"}.get(vtype, vtype or "불명")
    source = sel.get("source") or ""
    n_exp = len(block.get("experimentalValues") or [])
    note = f"EPI Suite {label} ({source})"
    if vtype == "ESTIMATED" and n_exp:
        note += f" · 실측값 {n_exp}건이 함께 있었으나 EPI Suite 가 추정값을 선택했다"
    return round(float(value), 2), note


def pubchem_experimental(key: str, timeout: int = 60) -> dict:
    """PubChem 에서 이 구조의 실측 녹는점·끓는점을 찾는다.

    왜 필요한가
      EPI Suite 의 MPBPWIN 은 구조에서 물성을 추정하는 프로그램이다. 추정은 빗나갈 수 있고,
      실제로 이 과제의 물질에서 크게 빗나갔다. 피페라진은 추정 7.3도인데 실측은 106도다.
      그 차이가 '반응 온도에서 고체인가 액체인가' 라는 결론을 뒤집는다.
      그래서 실측값이 있는 물질은 실측값으로 판단하고, 추정값은 함께 적어 둔다.

      EPI Suite 응답의 experimentalValues 칸은 그 서버에 실린 데이터베이스만 본다.
      거기에 없다고 세상에 실측값이 없는 것은 아니므로 PubChem 에도 물어본다.

    돌려주는 값의 단위는 섭씨다. 화씨나 켈빈으로 적힌 항목은 버린다. 단위를 섞으면
    고체인지 액체인지가 뒤바뀐다.
    """
    import json as _json
    import urllib.request

    result = {"mp_experimental_C": None, "bp_experimental_C": None, "source": "", "raw": {}}

    def _get(url):
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return _json.loads(r.read().decode("utf-8"))

    def _collect(node, heading, bag):
        if isinstance(node, dict):
            if node.get("TOCHeading") == heading:
                for info in node.get("Information", []) or []:
                    v = info.get("Value", {}) or {}
                    marked = v.get("StringWithMarkup")
                    if marked:
                        bag.append(marked[0].get("String", ""))
                    elif v.get("Number"):
                        unit = v.get("Unit", "")
                        bag.append(f"{v['Number'][0]} {unit}")
            for sub in node.values():
                _collect(sub, heading, bag)
        elif isinstance(node, list):
            for sub in node:
                _collect(sub, heading, bag)

    def _celsius(entries: list[str]) -> float | None:
        """섭씨로 적힌 첫 값을 고른다. 범위로 적혔으면 가운데 값을 쓴다.

        '157-159 °C' 의 가운데 하이픈은 범위를 뜻하지 음수가 아니다.
        숫자만 긁어모으면 157 과 -159 로 읽혀 평균이 -1 이 된다. 범위를 먼저 찾는다.
        """
        range_re = re.compile(
            r"(?<![\d.])(-?\d+(?:\.\d+)?)\s*(?:-|–|—|~|to)\s*(-?\d+(?:\.\d+)?)"
        )
        single_re = re.compile(r"(?<![\d.])(-?\d+(?:\.\d+)?)")

        for text in entries:
            if "°F" in text or "deg F" in text or re.search(r"\bK\b", text):
                continue
            if not ("°C" in text or "deg C" in text or text.strip().startswith("[")):
                continue
            m = range_re.search(text)
            if m:
                lo, hi = float(m.group(1)), float(m.group(2))
                return round((lo + hi) / 2, 2)
            m = single_re.search(text)
            if m:
                return round(float(m.group(1)), 2)
        return None

    try:
        cid = _get(
            f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/inchikey/{key}/cids/JSON"
        )["IdentifierList"]["CID"][0]
    except Exception:
        return result

    for heading, field in (("Melting Point", "mp_experimental_C"), ("Boiling Point", "bp_experimental_C")):
        try:
            rec = _get(
                "https://pubchem.ncbi.nlm.nih.gov/rest/pug_view/data/compound/"
                f"{cid}/JSON?heading={heading.replace(' ', '+')}"
            )
            bag: list[str] = []
            _collect(rec, heading, bag)
            result["raw"][heading] = bag[:3]
            result[field] = _celsius(bag)
        except Exception:
            continue

    if result["mp_experimental_C"] is not None or result["bp_experimental_C"] is not None:
        result["source"] = f"PubChem CID {cid} 실측값"
    return result


def pubchem_lookup(key: str) -> dict:
    """InChIKey 로 PubChem 에 물어 이름과 CAS 후보를 받아 온다.

    InChIKey 는 구조에서 계산한 값이라, 이것으로 찾으면 다른 물질이 걸릴 일이 없다.
    이름을 지어 적으면 EPI Suite 에서 엉뚱한 물질의 물성을 가져오게 되므로
    반드시 구조에서 출발해 찾는다.

    CAS 는 '후보' 로만 적는다. PubChem 의 동의어 목록에는 염 형태나 이성질체의
    번호가 섞여 있을 수 있어, 어느 것이 맞는지는 사람이 확인해야 한다.
    """
    import json as _json
    import urllib.error
    import urllib.request

    base = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/inchikey/" + key
    result = {"name_en": "", "cas_candidates": "", "pubchem_cid": "", "lookup_error": ""}

    try:
        with urllib.request.urlopen(base + "/property/IUPACName,Title/JSON", timeout=30) as r:
            props = _json.loads(r.read().decode("utf-8"))["PropertyTable"]["Properties"][0]
        result["pubchem_cid"] = str(props.get("CID", ""))
        result["name_en"] = props.get("Title") or props.get("IUPACName") or ""
    except urllib.error.HTTPError as e:
        result["lookup_error"] = f"PubChem 에 이 구조가 없다 (HTTP {e.code})"
        return result
    except Exception as e:
        result["lookup_error"] = f"PubChem 조회 실패: {type(e).__name__}"
        return result

    try:
        with urllib.request.urlopen(base + "/synonyms/JSON", timeout=30) as r:
            syns = _json.loads(r.read().decode("utf-8"))["InformationList"]["Information"][0]["Synonym"]
        cas = [s for s in syns if re.fullmatch(r"\d{2,7}-\d{2}-\d", s)]
        result["cas_candidates"] = " | ".join(cas[:3])
    except Exception:
        pass
    return result


# 상온에서 이 값을 넘으면 휘발성이 높다고 본다. 물의 25도 증기압이 약 24 mmHg 다.
VOLATILE_MMHG = 10.0
# 반응 온도가 끓는점에 이만큼까지 다가서면 끓어 날아갈 걱정을 해야 한다.
NEAR_BOILING_MARGIN_C = 30.0


def _num(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def analyze_state(row: dict, temp_c: float | None) -> dict:
    """한 물질이 그 단계의 반응 온도에서 어떤 상태인지, 무엇이 걸림돌인지 적는다.

    고체인지 액체인지만 보지 않는다. 교수님 과제가 묻는 것은 '고체화 되거나 기화되어
    반응이 어려워지는 경우' 이므로, 녹는점뿐 아니라 끓는점과 증기압까지 본다.

      - 녹는점보다 반응 온도가 낮으면 고체다. 반응물이면 녹이거나 흩어 넣어야 한다.
      - 끓는점보다 높으면 기체다. 닫힌 그릇이 아니면 날아간다.
      - 끓는점에 가까우면 끓어 넘칠 수 있다. 환류 장치가 필요한지 따진다.
      - 증기압이 높으면 끓는점 아래에서도 조금씩 날아간다.

    판정에 쓴 값이 실측인지 추정인지도 함께 적는다. 추정이 빗나가면 판정이 뒤집힌다.
    """
    mp = _num(row.get("mp_C"))
    bp = _num(row.get("bp_C"))
    vp = _num(row.get("vapor_pressure_mmHg"))
    role = (row.get("role") or "").lower()
    is_product = "product" in role

    out: dict = {
        "state_at_reaction_temperature": None,
        "state": None,
        "state_basis": None,
        "margin_to_melting_C": None,
        "margin_to_boiling_C": None,
        "issues": [],
    }
    if temp_c is None or (mp is None and bp is None):
        out["state_at_reaction_temperature"] = "반응 온도나 물성값이 없어 판정하지 않았다"
        return out

    if mp is not None and temp_c < mp:
        state = "고체"
        detail = f"{temp_c}°C 에서 고체 (녹는점 {mp}°C)"
    elif bp is not None and temp_c > bp:
        state = "기체"
        detail = f"{temp_c}°C 에서 기체 (끓는점 {bp}°C)"
    else:
        state = "액체"
        detail = f"{temp_c}°C 에서 액체 또는 용해 상태"

    out["state"] = state
    out["state_at_reaction_temperature"] = detail
    out["margin_to_melting_C"] = round(temp_c - mp, 1) if mp is not None else None
    out["margin_to_boiling_C"] = round(bp - temp_c, 1) if bp is not None else None

    estimated = "추정" in (row.get("mp_source") or "")
    out["state_basis"] = (
        ("추정 녹는점으로 판정했다. 실측이 다르면 결론이 뒤집힌다" if estimated
         else "실측 녹는점으로 판정했다")
        if mp is not None else "녹는점을 몰라 끓는점만으로 판정했다"
    )

    issues = []
    if state == "고체":
        gap = round(mp - temp_c, 1)
        if is_product:
            issues.append(
                f"생성물이 반응 온도보다 {gap}°C 높은 녹는점을 가진다. 반응 중에 석출될 수 있다. "
                "석출은 거르기 쉽다는 뜻이기도 하고, 반응이 덜 끝난 채 멈춘다는 뜻이기도 하다."
            )
        else:
            issues.append(
                f"반응물이 고체다. 녹는점이 반응 온도보다 {gap}°C 높다. "
                "용매에 녹이거나 잘게 흩어 넣어야 하고, 녹지 않으면 온도를 올려야 한다."
            )
    elif state == "기체":
        issues.append(
            "반응 온도가 끓는점보다 높다. 열린 그릇에서는 날아간다. "
            "닫힌 그릇을 쓰거나 온도를 낮춰야 한다."
        )
    else:
        if bp is not None and bp - temp_c < NEAR_BOILING_MARGIN_C:
            issues.append(
                f"끓는점까지 {round(bp - temp_c, 1)}°C 밖에 남지 않았다. 환류 장치가 필요하다."
            )
    if vp is not None and vp > VOLATILE_MMHG and state != "고체":
        issues.append(
            f"25°C 증기압이 {vp} mmHg 로 높다. 끓는점 아래에서도 조금씩 날아간다."
        )
    out["issues"] = issues
    return out


def summarize_steps(rows: list[dict], temps: dict) -> list[dict]:
    """단계마다 '이 반응을 실제로 걸 때 무엇이 문제인가' 를 한 줄로 모은다."""
    by_step: dict[str, list[dict]] = {}
    for r in rows:
        by_step.setdefault(str(r.get("step")), []).append(r)

    notes = []
    for step, molecules in sorted(by_step.items()):
        temp = temps.get(step)
        solids = [m for m in molecules if m.get("state") == "고체" and "product" not in (m.get("role") or "")]
        gases = [m for m in molecules if m.get("state") == "기체"]
        solid_products = [m for m in molecules if m.get("state") == "고체" and "product" in (m.get("role") or "")]

        parts = []
        if solids:
            names = ", ".join(m.get("name_en") or m.get("smiles", "") for m in solids)
            parts.append(f"반응 온도에서 고체인 반응물이 있다: {names}. 녹이거나 흩어 넣어야 한다")
        if gases:
            names = ", ".join(m.get("name_en") or m.get("smiles", "") for m in gases)
            parts.append(f"반응 온도에서 기체가 되는 물질이 있다: {names}. 닫힌 그릇이 필요하다")
        if solid_products:
            parts.append("생성물이 반응 온도에서 고체다. 반응 중 석출을 염두에 둔다")
        if not parts:
            parts.append("상태 때문에 걸리는 지점은 보이지 않는다")

        notes.append({
            "step": step,
            "reaction_temperature_C": temp,
            "n_solid_reactants": len(solids),
            "n_gaseous": len(gases),
            "product_is_solid": bool(solid_products),
            "reading": " / ".join(parts),
        })
    return notes


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key")
    ap.add_argument("--template", action="store_true", help="조회표를 만든다")
    ap.add_argument("--enrich", action="store_true",
                    help="PubChem 에서 InChIKey 로 이름과 CAS 후보를 받아 조회표에 채운다")
    ap.add_argument("--fetch", action="store_true",
                    help="EPI Suite API 에 SMILES 를 넣어 녹는점·끓는점을 직접 받아 채운다")
    args = ap.parse_args()

    out = target_dir(args.target_key)
    route_file = out / "route_reactions.json"
    if not route_file.exists():
        print(f"중단: 경로 파일이 없다: {rel(route_file)}. s1_route.py 를 먼저 돌린다.", file=sys.stderr)
        return 1
    sheet = out / "episuite_lookup.csv"

    if args.fetch:
        if not sheet.exists():
            print(f"중단: 조회표가 없다: {rel(sheet)}. 먼저 --template 로 만든다.", file=sys.stderr)
            return 1
        with sheet.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        fields = list(rows[0].keys()) if rows else COLUMNS
        for extra in ("vapor_pressure_mmHg", "mp_estimated_C", "bp_estimated_C",
                      "mp_experimental_C", "bp_experimental_C", "experimental_source",
                      "lookup_error"):
            if extra not in fields:
                fields.append(extra)

        ok = 0
        for r in rows:
            smiles = (r.get("smiles") or "").strip()
            if not smiles:
                continue
            try:
                data = episuite_query(smiles)
            except MissingResource as e:
                r["lookup_error"] = str(e).splitlines()[0]
                print(f"  실패 {smiles}: {r['lookup_error']}", file=sys.stderr)
                continue

            mp, mp_src = _pick(data.get("meltingPoint") or {})
            bp, bp_src = _pick(data.get("boilingPoint") or {})
            vp, _ = _pick(data.get("vaporPressure") or {})

            # EPI Suite 는 추정 프로그램이다. 실측값이 따로 있으면 그쪽이 앞선다.
            exp = pubchem_experimental((r.get("inchikey") or "").strip()) \
                if (r.get("inchikey") or "").strip() else {}
            exp_mp = exp.get("mp_experimental_C")
            exp_bp = exp.get("bp_experimental_C")

            r["mp_estimated_C"] = "" if mp is None else mp
            r["bp_estimated_C"] = "" if bp is None else bp
            r["mp_experimental_C"] = "" if exp_mp is None else exp_mp
            r["bp_experimental_C"] = "" if exp_bp is None else exp_bp
            r["experimental_source"] = exp.get("source", "")

            # 보고서가 읽는 칸에는 실측값을 우선해 넣고, 어느 쪽인지 출처에 적는다.
            r["mp_C"] = exp_mp if exp_mp is not None else ("" if mp is None else mp)
            r["bp_C"] = exp_bp if exp_bp is not None else ("" if bp is None else bp)
            r["mp_source"] = (exp["source"] if exp_mp is not None else mp_src)
            r["bp_source"] = (exp["source"] if exp_bp is not None else bp_src)
            if exp_mp is not None and mp is not None:
                r["mp_source"] += f" · EPI Suite 추정값은 {mp}°C 였다 (차이 {round(abs(exp_mp - mp), 1)}°C)"

            r["vapor_pressure_mmHg"] = "" if vp is None else vp
            r["lookup_error"] = ""
            ok += 1
            name = (r.get("name_en") or smiles)[:38]
            mark = "실측" if exp_mp is not None else "추정"
            extra = f" (추정 {mp}°C)" if exp_mp is not None else ""
            print(f"  {name:<40} 녹는점 {r['mp_C']}°C [{mark}]{extra} · 끓는점 {r['bp_C']}°C")

        with sheet.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print(f"\n{ok}/{len(rows)}개 물질의 물성을 EPI Suite 에서 받았다: {rel(sheet)}")
        print("이어서 --fetch 없이 다시 돌리면 반응 온도와 견주어 상태를 정리한다.")
        return 0

    if args.enrich:
        if not sheet.exists():
            print(f"중단: 조회표가 없다: {rel(sheet)}. 먼저 --template 로 만든다.", file=sys.stderr)
            return 1
        with sheet.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        fields = list(rows[0].keys()) if rows else COLUMNS
        for extra in ("cas_candidates", "pubchem_cid", "lookup_error"):
            if extra not in fields:
                fields.append(extra)

        for r in rows:
            key = (r.get("inchikey") or "").strip()
            if not key:
                continue
            info = pubchem_lookup(key)
            if info["name_en"] and not (r.get("name_en") or "").strip():
                r["name_en"] = info["name_en"]
            r["cas_candidates"] = info["cas_candidates"]
            r["pubchem_cid"] = info["pubchem_cid"]
            r["lookup_error"] = info["lookup_error"]
            label = info["name_en"] or info["lookup_error"] or "찾지 못함"
            print(f"  {key} -> {label}")
            if info["cas_candidates"]:
                print(f"      CAS 후보: {info['cas_candidates']}")

        with sheet.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print(f"\n이름과 CAS 후보를 채웠다: {rel(sheet)}")
        print("cas 칸은 비워 두었다. CAS 후보 중 맞는 것을 직접 확인해 옮겨 적는다.")
        print("틀린 CAS 는 조용히 다른 물질의 물성을 가져온다.")
        return 0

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
        r.update(analyze_state(r, temps.get(str(r["step"]))))

    step_notes = summarize_steps(rows, temps)

    payload = {
        "target": args.target_key,
        "source": "EPI Suite (https://episuite.dev)",
        "method": (
            "episuite.dev 의 공개 HTTP API 에 SMILES 를 넣어 받았다 "
            "(명세: https://episuite.dev/api, 모듈 mpbpvp). 사람이 옮겨 적지 않았다. "
            "실측값은 PubChem 에서 InChIKey 로 따로 조회해 함께 적었다."
        ),
        "value_priority": (
            "실측값이 있으면 실측값을 쓴다. EPI Suite 의 MPBPWIN 은 구조에서 물성을 추정하는 "
            "프로그램이고, 이 과제의 물질에서 크게 빗나갔다. 피페라진은 추정 7.3도, 실측 106도로 "
            "99도 차이가 났고 그 차이가 반응 온도에서 고체인지 액체인지를 뒤집는다."
        ),
        "rules": [
            "실험값이 있으면 추정값보다 우선한다. 어느 쪽인지 각 행의 source 열에 적혀 있다.",
            "반응 온도가 녹는점보다 낮으면 고체, 끓는점보다 높으면 기체다.",
            "반응 온도는 ASKCOS 조건의 temperature 에서 가져왔다.",
        ],
        "reaction_temperature_C_by_step": temps or None,
        "temperature_note": None if temps else "조건 예측 결과가 없어 상태 판정을 하지 못했다.",
        "per_step_reading": step_notes,
        "analysis_rules": {
            "volatile_above_mmHg": VOLATILE_MMHG,
            "near_boiling_margin_C": NEAR_BOILING_MARGIN_C,
            "note": (
                "녹는점만 보지 않는다. 끓는점에 가까우면 끓어 날아가고, 증기압이 높으면 "
                "끓는점 아래에서도 날아간다. 생성물이 고체면 반응 중 석출을 생각해야 한다."
            ),
        },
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
