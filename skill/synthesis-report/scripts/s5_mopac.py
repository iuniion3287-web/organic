"""5단계 · MOPAC 반경험적 계산 (추가 분석)

프로그램: MOPAC (http://openmopac.net, conda-forge `mopac`)
3D 구조 : RDKit ETKDG + MMFF94

절차 (수업 w4-2 / w13 4.3 와 같은 순서)
  1) `CHARGES`           전하를 띠는 원자와 전체 전하를 먼저 점검한다. 계산은 여기서 끝난다.
  2) `PM6 pKa CHARGE=n`  O-H 수소의 pKa 를 계산한다.

지켜야 할 것
- pKa 옵션은 PM6 에서만 동작한다. 키워드에서 PM6 를 빼면 MOPAC 이 계산을 중단한다.
- pKa 는 산소에 붙은 이온화 가능 수소(O-H)에만 적용된다.
  N-H 일반 이온화, 염기성 자리의 양성자화, 전체 이온화 상태 예측에는 쓰지 않는다.
- geometry optimization 에 COSMO 를 넣지 않는다. pKa 단계에서 MOPAC 이 알아서 쓴다.
- 계산값은 추정이며 실험 pKa 와 다를 수 있다.
- .out 을 손으로 고치는 것은 재계산이 아니다.

사용:
  python s5_mopac.py --validate                     아세트산으로 설치 검증 (수업 기준값 pKa 4.960)
  python s5_mopac.py <target_key>                   targets.json 의 표적과 경로 중간체를 계산
  python s5_mopac.py --smiles "CCO" --label ethanol 임의 분자 한 개
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    append_manifest,
    load_config,
    load_targets,
    read_json,
    rel,
    resolve,
    run_record,
    target_dir,
    write_json,
)

VALIDATION = {
    "label": "acetic_acid",
    "smiles": "CC(=O)O",
    "expected_atom": 8,
    "expected_pka": 4.960,
    "tolerance": 0.15,
    "source": "수업자료 week4-2 'ACTUAL .out · pKa table'",
}


def build_mop(smiles: str, keywords: str, title: str, comment: str) -> tuple[str, list[str]]:
    """SMILES 에서 .mop 본문을 만든다. 반환값은 (본문, 1-based 원소기호 목록)."""
    from rdkit import Chem
    from rdkit.Chem import AllChem

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise MissingResource(f"SMILES 를 읽을 수 없다: {smiles}")
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 0xC0FFEE  # 좌표를 재현 가능하게 고정한다
    if AllChem.EmbedMolecule(mol, params) != 0:
        raise MissingResource(f"3D 좌표를 만들지 못했다: {smiles}")
    AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)

    conf = mol.GetConformer()
    lines = [keywords, title, comment]
    symbols = []
    for atom in mol.GetAtoms():
        p = conf.GetAtomPosition(atom.GetIdx())
        symbols.append(atom.GetSymbol())
        lines.append(
            f"{atom.GetSymbol():<2s} {p.x:12.6f} 1 {p.y:12.6f} 1 {p.z:12.6f} 1"
        )
    return "\n".join(lines) + "\n", symbols


def run_mopac(mopac_exe: Path, mop_path: Path) -> tuple[int, str]:
    """MOPAC 을 돌리고 (종료코드, .out 내용) 을 돌려준다. 출력은 입력과 같은 폴더에 생긴다."""
    proc = subprocess.run(
        [str(mopac_exe), mop_path.name],
        cwd=str(mop_path.parent),
        capture_output=True,
        text=True,
        timeout=1800,
    )
    out_path = mop_path.with_suffix(".out")
    text = out_path.read_text(encoding="utf-8", errors="replace") if out_path.exists() else ""
    return proc.returncode, text


def parse_charges(out_text: str) -> dict:
    """`CHARGES` 출력 해석. 전하 자리가 없으면 NO CHARGES FOUND 가 나온다."""
    res = {"no_charges_found": "NO CHARGES FOUND" in out_text.upper(), "ions": [], "computed_charge": None}
    m = re.search(r"COMPUTED CHARGE ON SYSTEM:\s*([-+]?\d+)", out_text, re.I)
    if m:
        res["computed_charge"] = int(m.group(1))
    for mm in re.finditer(r"^\s*Ion\s+Atom No\.\s+(\d+)\s+([A-Za-z]{1,2})\s+([-+]?\d+)", out_text, re.M | re.I):
        res["ions"].append({"atom": int(mm.group(1)), "element": mm.group(2), "charge": int(mm.group(3))})
    if not res["ions"]:
        for mm in re.finditer(r"^\s*Ion\s+(\d+)\s+([A-Za-z]{1,2})\s+([-+]?\d+)\s*$", out_text, re.M):
            res["ions"].append({"atom": int(mm.group(1)), "element": mm.group(2), "charge": int(mm.group(3))})
    return res


def parse_pka(out_text: str) -> list[dict]:
    """`pKa for hydroxyl hydrogens` 표에서 (원자번호, pKa) 쌍을 모은다."""
    idx = out_text.lower().find("pka for hydroxyl hydrogens")
    if idx < 0:
        return []
    block = out_text[idx: idx + 4000]
    seen: dict[int, float] = {}
    for mm in re.finditer(r"^\s*(\d+)\s+([-+]?\d+\.\d+)\s*$", block, re.M):
        seen[int(mm.group(1))] = float(mm.group(2))
    for mm in re.finditer(r"^\s*(\d+)\s+([-+]?\d+\.\d+)\s+(\d+)\s+([-+]?\d+\.\d+)\s*$", block, re.M):
        seen[int(mm.group(1))] = float(mm.group(2))
        seen[int(mm.group(3))] = float(mm.group(4))
    return [{"atom": a, "pka": p} for a, p in sorted(seen.items())]


def ended_normally(out_text: str) -> bool:
    return "JOB ENDED NORMALLY" in out_text.upper()


def parse_properties(out_text: str) -> dict:
    """PM6 계산이 낸 전자구조·열역학 값을 읽는다.

    표적 분자에 O-H 가 없으면 pKa 표가 비어 있다. 그때도 이 값들은 비교에 쓸 수 있다.
    모두 PM6 반경험적 계산의 추정치이고 실험값이 아니다.
    """
    pats = {
        "heat_of_formation_kcal_per_mol": r"FINAL HEAT OF FORMATION\s*=\s*([-+]?\d+\.\d+)\s*KCAL",
        "total_energy_eV": r"TOTAL ENERGY\s*=\s*([-+]?\d+\.\d+)\s*EV",
        "homo_eV": r"HOMO LUMO ENERGIES \(EV\)\s*=\s*([-+]?\d+\.\d+)",
        "ionization_potential_eV": r"IONIZATION POTENTIAL\s*=\s*([-+]?\d+\.\d+)",
        # 쌍극자 표의 마지막 SUM 행 TOTAL 열이 전체 쌍극자 모멘트다 (debye)
        "dipole_debye": r"^\s*SUM\s+[-+]?[\d.]+\s+[-+]?[\d.]+\s+[-+]?[\d.]+\s+([\d.]+)\s*$",
        "molecular_weight": r"MOLECULAR WEIGHT\s*=\s*([\d.]+)",
        "cosmo_area_A2": r"COSMO AREA\s*=\s*([\d.]+)",
        "cosmo_volume_A3": r"COSMO VOLUME\s*=\s*([\d.]+)",
    }
    res: dict = {}
    for key, pat in pats.items():
        m = re.search(pat, out_text, re.I | re.M)
        res[key] = float(m.group(1)) if m else None

    m = re.search(r"HOMO LUMO ENERGIES \(EV\)\s*=\s*([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)", out_text, re.I)
    if m:
        homo, lumo = float(m.group(1)), float(m.group(2))
        res["homo_eV"], res["lumo_eV"] = homo, lumo
        res["homo_lumo_gap_eV"] = round(lumo - homo, 4)
    else:
        res["lumo_eV"] = None
        res["homo_lumo_gap_eV"] = None
    res["_note"] = "PM6 반경험적 계산의 추정치다. 실험값이 아니다."
    return res


def compute_one(mopac_exe: Path, workdir: Path, label: str, smiles: str, charge: int = 0) -> dict:
    workdir.mkdir(parents=True, exist_ok=True)
    result: dict = {"label": label, "smiles": smiles, "files": {}, "stages": {}}

    # 1) CHARGES 점검
    body, symbols = build_mop(
        smiles, "CHARGES", f"{label} charge check", "RDKit ETKDG + MMFF94, Cartesian coordinates in Angstrom"
    )
    mop = workdir / f"{label}_charges.mop"
    mop.write_text(body, encoding="utf-8")
    rc, out_text = run_mopac(mopac_exe, mop)
    result["files"]["charges_mop"] = rel(mop)
    result["files"]["charges_out"] = rel(mop.with_suffix(".out"))
    result["stages"]["charges"] = {
        "returncode": rc,
        "ended_normally": ended_normally(out_text),
        **parse_charges(out_text),
    }

    # 2) PM6 + COSMO(물) — 구조 최적화와 전자구조·열역학 값.
    #    pKa 키워드를 쓰면 O-H 가 없는 분자에서 MOPAC 이 계산을 아예 하지 않으므로,
    #    물성은 이 단계에서 따로 얻는다. 수업 w13 과 같은 설정이다.
    body, _ = build_mop(
        smiles,
        f"PM6 EPS=78.4 CHARGE={charge}",
        f"{label} PM6 COSMO(water)",
        "RDKit ETKDG + MMFF94, Cartesian coordinates in Angstrom",
    )
    mop = workdir / f"{label}_pm6.mop"
    mop.write_text(body, encoding="utf-8")
    rc, out_text = run_mopac(mopac_exe, mop)
    result["files"]["pm6_mop"] = rel(mop)
    result["files"]["pm6_out"] = rel(mop.with_suffix(".out"))
    result["stages"]["pm6"] = {
        "returncode": rc,
        "ended_normally": ended_normally(out_text),
        "keywords": f"PM6 EPS=78.4 CHARGE={charge}",
        "solvent": "COSMO, EPS=78.4 (물)",
        "properties": parse_properties(out_text),
    }

    # 3) PM6 pKa — PM6 를 빼면 MOPAC 이 중단한다
    body, _ = build_mop(
        smiles,
        f"PM6 pKa CHARGE={charge}",
        f"{label} O-H pKa",
        "RDKit ETKDG + MMFF94, Cartesian coordinates in Angstrom",
    )
    mop = workdir / f"{label}_pka.mop"
    mop.write_text(body, encoding="utf-8")
    rc, out_text = run_mopac(mopac_exe, mop)
    pka = parse_pka(out_text)
    result["files"]["pka_mop"] = rel(mop)
    result["files"]["pka_out"] = rel(mop.with_suffix(".out"))
    result["stages"]["pka"] = {
        "returncode": rc,
        "ended_normally": ended_normally(out_text),
        "charge_keyword": f"CHARGE={charge}",
        "hydroxyl_pka": pka,
        "note": "O-H 수소만 해당.",
        "not_applicable": "No '-O-H' groups found" in out_text,
        "message": (
            "이 분자에는 산소에 붙은 수소가 없어 MOPAC 이 pKa 계산을 하지 않았다. "
            "'JOB ENDED NORMALLY' 가 찍혀도 계산된 pKa 는 없다."
            if "No '-O-H' groups found" in out_text
            else None
        ),
    }
    result["atom_symbols_1based"] = {str(i + 1): s for i, s in enumerate(symbols)}
    return result


def find_mopac() -> Path:
    cfg = load_config()
    return resolve(cfg, "mopac_exe")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key", nargs="?")
    ap.add_argument("--validate", action="store_true", help="아세트산으로 설치 검증")
    ap.add_argument("--smiles")
    ap.add_argument("--label")
    ap.add_argument("--charge", type=int, default=0)
    args = ap.parse_args()

    try:
        mopac_exe = find_mopac()
    except MissingResource as e:
        print(f"중단: {e}", file=sys.stderr)
        return 1

    if args.validate:
        workdir = Path(__file__).resolve().parents[3] / "experiment" / "mopac_validation"
        res = compute_one(mopac_exe, workdir, VALIDATION["label"], VALIDATION["smiles"])
        got = {p["atom"]: p["pka"] for p in res["stages"]["pka"]["hydroxyl_pka"]}
        expected = VALIDATION["expected_pka"]
        match = any(abs(v - expected) <= VALIDATION["tolerance"] for v in got.values())
        res["validation"] = {
            "expected_pka": expected,
            "expected_atom": VALIDATION["expected_atom"],
            "tolerance": VALIDATION["tolerance"],
            "observed": got,
            "passed": bool(match),
            "reference": VALIDATION["source"],
        }
        write_json(workdir / "mopac_validation.json", res)
        print(f"MOPAC 검증 · 관측 pKa {got} / 기준 {expected}±{VALIDATION['tolerance']} → "
              f"{'일치' if match else '불일치'}")
        print(f"기록: {rel(workdir / 'mopac_validation.json')}")
        return 0 if match else 1

    if args.smiles:
        label = args.label or "molecule"
        workdir = Path(__file__).resolve().parents[3] / "experiment" / "mopac_adhoc"
        res = compute_one(mopac_exe, workdir, label, args.smiles, args.charge)
        write_json(workdir / f"{label}_mopac.json", res)
        print(res["stages"]["pka"]["hydroxyl_pka"])
        return 0

    if not args.target_key:
        ap.error("target_key, --smiles, --validate 중 하나가 필요하다")

    targets = load_targets()
    if args.target_key not in targets:
        print(f"알 수 없는 target_key: {args.target_key}", file=sys.stderr)
        return 2
    out = target_dir(args.target_key)
    route_file = out / "route_reactions.json"
    if not route_file.exists():
        msg = f"경로 파일이 없다: {rel(route_file)}. s1_route.py 를 먼저 돌린다."
        append_manifest(args.target_key, run_record("s5_mopac", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1

    route = read_json(route_file)
    # 표적 + 경로에 등장하는 모든 고유 분자
    mols: dict[str, str] = {args.target_key: targets[args.target_key]["smiles"]}
    for step in route["steps"]:
        for i, r in enumerate(step["reactants"], 1):
            mols[f"step{step['forward_step']}_reactant{i}"] = r
        mols[f"step{step['forward_step']}_product"] = step["product"]

    workdir = out / "mopac"
    results = []
    for label, smi in mols.items():
        try:
            results.append(compute_one(mopac_exe, workdir, label, smi, args.charge))
            print(f"  {label:26s} ok")
        except Exception as e:  # 한 분자 실패가 전체를 멈추지 않게 하되 기록은 남긴다
            results.append({"label": label, "smiles": smi, "error": str(e)})
            print(f"  {label:26s} 실패: {e}", file=sys.stderr)

    payload = {
        "target": args.target_key,
        "program": "MOPAC",
        "program_path": str(mopac_exe),
        "geometry": "RDKit ETKDG(seed=0xC0FFEE) + MMFF94",
        "procedure": ["CHARGES", "PM6 pKa CHARGE=n"],
        "caveats": [
            "pKa 는 O-H 수소에만 적용된다.",
            "계산값은 추정이며 실험 pKa 와 다를 수 있다.",
            "pKa 옵션은 PM6 에서만 동작한다.",
        ],
        "molecules": results,
    }
    path = write_json(out / "mopac_results.json", payload)
    n_ok = sum(1 for r in results if "error" not in r and r["stages"]["pka"]["ended_normally"])
    append_manifest(
        args.target_key,
        run_record(
            "s5_mopac",
            status="ok" if n_ok else "failed",
            program=str(mopac_exe),
            n_molecules=len(results),
            n_normal_termination=n_ok,
            outputs=[rel(path), rel(workdir)],
        ),
    )
    print(f"MOPAC {n_ok}/{len(results)} 정상 종료 · 기록 {rel(path)}")
    return 0 if n_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
