"""반응 자리의 3차원 접근성을 MOPAC 이 최적화한 구조에서 잰다.

수율 모델은 반응이 되는지 안 되는지를 2차원 구조(SMILES)만 보고 답한다. 왜 안 되는지는
답하지 않는다. 이 단계는 그 자리를 3차원으로 열어 본다. **반응물이 서로 닿을 수 있는가**
를 재는 것이다. 자리가 막혀 있으면 조건을 바꿔도 반응이 느리다.

재는 값은 두 가지다. 둘 다 반응 자리 원자를 가운데에 두고 잰다.

  묻힌 부피 (%Vbur)
      반지름 3.5 Å 짜리 공을 반응 자리에 씌우고, 그 공 안을 다른 원자의 반데르발스 부피가
      몇 %나 차지하는지 센다. 높을수록 둘레가 꽉 차 있다는 뜻이다. 금속 착물의 리간드
      부피를 재는 데 쓰는 값을 반응 자리에 그대로 적용한 것이다.

  드러난 표면적 (SASA)
      반지름 1.4 Å 짜리 공을 반응 자리 둘레에 굴려, 그 공이 닿을 수 있는 넓이를 Å² 로
      잰다. Shrake–Rupley 방법이다. 반응물이 실제로 닿을 수 있는 넓이이므로, 자리가
      얼마나 열려 있는지를 바로 말해 준다. 0 이면 둘레 원자에 완전히 덮여 있다는 뜻이다.

      사방으로 선을 그어 막히지 않은 방향을 세는 방법도 써 보았으나 쓰지 않는다. 결합한
      이웃 원자는 1.2~1.5 Å 거리에 있는데 그 반데르발스 반지름이 1.5 Å 을 넘어, 반응
      자리가 이웃의 구 **안에** 들어간다. 그러면 모든 방향이 막힌 것으로 세어져 카보닐
      탄소가 0.0% 로 나왔다. 자리마다 값이 뭉개져 견줄 수 없다. SASA 는 둘레 원자가
      가린 만큼만 깎으므로 이 문제가 없다.

좌표를 지어내지 않는다. `s5_mopac.py` 가 남긴 `*_pm6.out` 의 **마지막** CARTESIAN
COORDINATES 토막, 곧 최적화가 끝난 구조만 읽는다. 그 토막이 없으면 없다고 적고 그 분자는
건너뛴다. 원자 차례가 SMILES 에서 만든 것과 어긋나도 건너뛴다. 어긋난 차례로 재면 엉뚱한
원자를 반응 자리로 잡는다.

**이 스크립트는 Discovery Studio Visualizer 가 아니다.** DSV 는 구조를 눈으로 보는
프로그램이고 접근성을 숫자로 내놓지 않는다. 그래서 여기서 숫자를 재고, 같은 구조를
`geom3d/*.pdb` 로 내보낸다. DSV 가 깔려 있으면 그 파일을 열어 눈으로 확인할 수 있다.
보고서에는 **MOPAC 최적화 구조에서 쟀다**고 적는다. DSV 로 쟀다고 적지 않는다.

쓰는 법:

    python skill/synthesis-report/scripts/s14_geom3d.py vortioxetine
    python skill/synthesis-report/scripts/s14_geom3d.py celecoxib

결과는 `experiment/<표적>/geom3d.json` 과 `experiment/<표적>/geom3d/` 에 쌓인다.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from common import (
    MissingResource,
    REPO_ROOT,
    append_manifest,
    read_json,
    rel,
    run_record,
    target_dir,
    write_json,
)

# 반데르발스 반지름 (Å). Bondi 1964, Mantina 2009 보정판.
VDW = {
    "H": 1.20, "B": 1.92, "C": 1.70, "N": 1.55, "O": 1.52, "F": 1.47,
    "Si": 2.10, "P": 1.80, "S": 1.80, "Cl": 1.75, "Br": 1.85, "I": 1.98,
}

# 반응 자리를 찾는 SMARTS. (이름, SMARTS, 그 자리가 무엇을 하는가)
# 첫 번째로 맞는 원자를 반응 자리로 삼는다. 반응이 실제로 그 자리에서 일어나는지는
# 경로 파일이 말한다. 여기서는 '반응할 수 있는 자리' 를 찾을 뿐이다.
SITE_PATTERNS = [
    ("aryl_halide_carbon", "[c;$(c[F,Cl,Br,I])]",
     "방향족 탄소에 할로젠이 붙은 자리. 교차 커플링에서 금속이 끼어드는 자리다"),
    ("thiol_sulfur", "[SX2;H1]",
     "싸이올 황. 싸이오에터 결합을 만들 때 친핵체로 쓰인다"),
    ("secondary_amine_nitrogen", "[NX3;H1;!$(N[C,S]=[O,S]);!$(Nc)]",
     "이차 아민 질소. 피페라진의 N–H 처럼 C–N 커플링의 친핵체다"),
    ("primary_amine_nitrogen", "[NX3;H2;!$(N[C,S]=[O,S])]",
     "일차 아민 질소. C–N 결합을 새로 만드는 자리다"),
    ("sulfonamide_nitrogen", "[NX3;H2][SX4](=O)=O",
     "설폰아마이드 질소"),
    ("carbonyl_carbon", "[CX3;$([CX3]=O);!$([CX3](=O)[OX2H1])]",
     "카보닐 탄소. 축합 반응에서 친핵체가 달려드는 자리다"),
]

SPHERE_RADIUS = 3.5   # Å. 묻힌 부피를 재는 공의 반지름.
GRID_STEP = 0.10      # Å. 묻힌 부피를 세는 격자 간격.
PROBE_RADIUS = 1.4    # Å. SASA 를 잴 때 굴리는 공의 반지름. 물 분자 크기로, 관례값이다.
SASA_POINTS = 4096    # SASA 를 셀 때 원자 둘레에 뿌리는 점의 수.


def parse_last_geometry(out_path: Path):
    """`*_pm6.out` 의 마지막 CARTESIAN COORDINATES 토막을 (기호, x, y, z) 목록으로.

    MOPAC 은 들어간 구조를 한 번, 최적화가 끝난 구조를 한 번 찍는다. **마지막 것**이
    최적화된 구조다. 첫 토막을 읽으면 최적화 전 구조를 재게 된다.
    """
    text = out_path.read_text(encoding="utf-8", errors="replace")
    blocks = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "CARTESIAN COORDINATES" not in line:
            continue
        atoms = []
        for raw in lines[i + 1:]:
            m = re.match(
                r"\s*(\d+)\s+([A-Za-z]{1,2})\s+"
                r"(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$",
                raw,
            )
            if m:
                atoms.append((m.group(2), float(m.group(3)),
                              float(m.group(4)), float(m.group(5))))
            elif atoms:
                break
            elif raw.strip() and not raw.strip().startswith(("NO.", "ATOM")):
                if re.match(r"\s*(NO\.|\d)", raw) is None and len(atoms) == 0:
                    continue
        if atoms:
            blocks.append(atoms)
    return blocks[-1] if blocks else None


def fibonacci_directions(n):
    """공 위에 고르게 퍼진 n 개 방향. 난수를 쓰지 않으므로 돌릴 때마다 같다."""
    import math

    golden = math.pi * (3.0 - math.sqrt(5.0))
    dirs = []
    for i in range(n):
        z = 1.0 - (2.0 * i + 1.0) / n
        r = math.sqrt(max(0.0, 1.0 - z * z))
        theta = golden * i
        dirs.append((r * math.cos(theta), r * math.sin(theta), z))
    return dirs


def buried_volume(coords, radii, center_index):
    """반응 자리 둘레 공 안을 다른 원자가 차지한 비율 (%).

    가운데 원자 제 부피는 세지 않는다. 제 부피를 세면 모든 자리가 같은 만큼 올라가
    자리끼리 견줄 수 없다.
    """
    import numpy as np

    pos = np.asarray(coords, dtype=float)
    rad = np.asarray(radii, dtype=float)
    center = pos[center_index]

    step = GRID_STEP
    axis = np.arange(-SPHERE_RADIUS, SPHERE_RADIUS + step / 2, step)
    gx, gy, gz = np.meshgrid(axis, axis, axis, indexing="ij")
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    inside = (pts ** 2).sum(axis=1) <= SPHERE_RADIUS ** 2
    pts = pts[inside] + center
    if pts.size == 0:
        return None

    occupied = np.zeros(len(pts), dtype=bool)
    for i, (p, r) in enumerate(zip(pos, rad)):
        if i == center_index:
            continue
        d2 = ((pts - p) ** 2).sum(axis=1)
        occupied |= d2 <= r * r
    return round(100.0 * float(occupied.sum()) / len(pts), 2)


def accessible_surface(coords, radii, center_index):
    """반응 자리에서 1.4 Å 공이 닿을 수 있는 넓이 (Å²) 와 제 표면 중 드러난 몫 (%).

    Shrake–Rupley. 원자 둘레 (제 반지름 + 공 반지름) 자리에 점을 고르게 뿌리고, 다른
    원자의 (반지름 + 공 반지름) 구 안에 들어가지 않은 점만 센다.
    """
    import numpy as np

    pos = np.asarray(coords, dtype=float)
    rad = np.asarray(radii, dtype=float) + PROBE_RADIUS
    r_self = float(rad[center_index])
    center = pos[center_index]

    dirs = np.asarray(fibonacci_directions(SASA_POINTS), dtype=float)
    pts = center + dirs * r_self

    free = np.ones(SASA_POINTS, dtype=bool)
    for i, (p, r) in enumerate(zip(pos, rad)):
        if i == center_index:
            continue
        if np.linalg.norm(p - center) > r + r_self:
            continue
        free &= ((pts - p) ** 2).sum(axis=1) > r * r

    fraction = float(free.sum()) / SASA_POINTS
    area = 4.0 * 3.141592653589793 * r_self * r_self * fraction
    return round(area, 2), round(100.0 * fraction, 2)


def nearest_other_heavy(coords, symbols, center_index, bonded):
    """반응 자리에 가장 가까운, 붙어 있지 않은 무거운 원자까지의 거리 (Å)."""
    import math

    cx, cy, cz = coords[center_index]
    best = None
    for i, ((x, y, z), s) in enumerate(zip(coords, symbols)):
        if i == center_index or s == "H" or i in bonded:
            continue
        d = math.dist((cx, cy, cz), (x, y, z))
        if best is None or d < best[0]:
            best = (d, i, s)
    if best is None:
        return None
    return {"distance_A": round(best[0], 3),
            "atom_index_1based": best[1] + 1,
            "element": best[2]}


def write_pdb(path: Path, symbols, coords, title):
    """같은 구조를 PDB 로 내보낸다. Discovery Studio Visualizer 가 여는 형식이다."""
    lines = [f"TITLE     {title}",
             "REMARK    MOPAC PM6 COSMO(water) 로 최적화한 구조. 좌표 단위 Å.",
             "REMARK    이 파일은 보기 위한 것이다. 접근성 수치는 geom3d.json 에 있다."]
    for i, (s, (x, y, z)) in enumerate(zip(symbols, coords), start=1):
        lines.append(
            f"HETATM{i:5d} {s:<4s}LIG A   1    "
            f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00          {s:>2s}"
        )
    lines.append("END")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def analyse_molecule(mol_record, pdb_dir):
    """분자 하나의 반응 자리들을 재서 기록 한 덩어리로 돌려준다."""
    from rdkit import Chem

    label = mol_record.get("label", "?")
    smiles = mol_record.get("smiles")
    out_rel = (mol_record.get("files") or {}).get("pm6_out")
    result = {"label": label, "smiles": smiles, "pm6_out": out_rel}

    if not out_rel:
        result["status"] = "skipped"
        result["reason"] = "mopac_results.json 에 pm6_out 경로가 없다."
        return result
    out_path = REPO_ROOT / out_rel
    if not out_path.exists():
        result["status"] = "skipped"
        result["reason"] = f"MOPAC 출력 파일이 없다: {out_rel}"
        return result

    geom = parse_last_geometry(out_path)
    if not geom:
        result["status"] = "skipped"
        result["reason"] = (
            f"{out_rel} 에 CARTESIAN COORDINATES 토막이 없다. "
            "최적화가 끝나지 않은 출력이다."
        )
        return result

    symbols = [a[0] for a in geom]
    coords = [(a[1], a[2], a[3]) for a in geom]

    mol = Chem.AddHs(Chem.MolFromSmiles(smiles)) if smiles else None
    if mol is None:
        result["status"] = "skipped"
        result["reason"] = "SMILES 를 읽지 못했다."
        return result

    rd_symbols = [a.GetSymbol() for a in mol.GetAtoms()]
    if rd_symbols != symbols:
        result["status"] = "skipped"
        result["reason"] = (
            "SMILES 에서 만든 원자 차례가 MOPAC 출력의 차례와 다르다. "
            f"SMILES {len(rd_symbols)} 개, MOPAC {len(symbols)} 개. "
            "차례가 어긋나면 엉뚱한 원자를 반응 자리로 잡는다."
        )
        return result

    radii = [VDW.get(s, 1.70) for s in symbols]
    unknown = sorted({s for s in symbols if s not in VDW})
    if unknown:
        result["vdw_radius_defaulted"] = unknown

    sites = []
    for name, smarts, role in SITE_PATTERNS:
        patt = Chem.MolFromSmarts(smarts)
        if patt is None:
            continue
        for match in mol.GetSubstructMatches(patt):
            idx = match[0]
            bonded = {n.GetIdx() for n in mol.GetAtomWithIdx(idx).GetNeighbors()}
            area, exposed = accessible_surface(coords, radii, idx)
            sites.append({
                "site": name,
                "role": role,
                "atom_index_1based": idx + 1,
                "element": symbols[idx],
                "buried_volume_percent": buried_volume(coords, radii, idx),
                "accessible_surface_A2": area,
                "exposed_fraction_percent": exposed,
                "nearest_nonbonded_heavy_atom": nearest_other_heavy(
                    coords, symbols, idx, bonded),
            })

    result["atom_count"] = len(symbols)
    result["sites"] = sites
    if not sites:
        result["status"] = "ok"
        result["reason"] = (
            "찾는 반응 자리(아릴 할라이드 탄소, 싸이올 황, 아민 질소, 카보닐 탄소)가 "
            "이 분자에 없다. 좌표는 읽었다."
        )
    else:
        result["status"] = "ok"

    pdb = write_pdb(pdb_dir / f"{label}.pdb", symbols, coords,
                    f"{label}  {smiles or ''}".strip())
    result["pdb"] = rel(pdb)
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="MOPAC 최적화 구조에서 반응 자리의 3차원 접근성을 잰다.")
    ap.add_argument("target", help="표적 이름 (experiment/ 아래 폴더 이름)")
    args = ap.parse_args(argv)
    key = args.target

    tdir = target_dir(key)
    src = tdir / "mopac_results.json"
    if not src.exists():
        raise MissingResource(
            f"{rel(src)} 이 없다. 먼저 s5_mopac.py 를 돌려 구조를 최적화한다:\n"
            f"    python skill/synthesis-report/scripts/s5_mopac.py {key}"
        )

    try:
        import numpy  # noqa: F401
        from rdkit import Chem  # noqa: F401
    except ImportError as exc:
        raise MissingResource(
            f"접근성을 재려면 numpy 와 rdkit 이 있어야 한다. 없는 것: {exc.name}\n"
            "대신 쓸 값을 만들지 않는다. 설치한 뒤 다시 돌린다."
        ) from exc

    mopac = read_json(src)
    pdb_dir = tdir / "geom3d"
    molecules = [analyse_molecule(m, pdb_dir) for m in mopac.get("molecules", [])]

    measured = [m for m in molecules if m["status"] == "ok"]
    skipped = [m for m in molecules if m["status"] == "skipped"]
    site_total = sum(len(m.get("sites") or []) for m in measured)

    payload = {
        "target": key,
        "measures": {
            "buried_volume_percent": (
                f"반응 자리를 가운데로 한 반지름 {SPHERE_RADIUS} Å 공 안에서 다른 원자의 "
                f"반데르발스 부피가 차지하는 비율. 격자 {GRID_STEP} Å. 가운데 원자 제 "
                "부피는 세지 않는다. 높을수록 자리가 막혀 있다."
            ),
            "accessible_surface_A2": (
                f"반지름 {PROBE_RADIUS} Å 공을 반응 자리 둘레에 굴렸을 때 그 공이 닿는 "
                f"넓이 (Å²). Shrake–Rupley, 점 {SASA_POINTS} 개. 반응물이 닿을 수 있는 "
                "넓이이므로 클수록 자리가 열려 있다. 0 이면 완전히 덮여 있다."
            ),
            "exposed_fraction_percent": (
                "그 넓이가 이 원자의 온 표면 중 몇 %인지. 원소마다 반지름이 달라 넓이만 "
                "견주면 큰 원자가 유리해 보이므로 몫도 함께 적는다."
            ),
            "nearest_nonbonded_heavy_atom": (
                "반응 자리에 가장 가까운, 붙어 있지 않은 무거운 원자까지의 거리."
            ),
        },
        "geometry_source": (
            "MOPAC PM6 COSMO(water) 가 최적화한 구조. *_pm6.out 의 마지막 "
            "CARTESIAN COORDINATES 토막."
        ),
        "not_dsv": (
            "Discovery Studio Visualizer 로 잰 값이 아니다. DSV 는 구조를 눈으로 보는 "
            "프로그램이고 이 수치를 내놓지 않는다. 같은 구조를 geom3d/*.pdb 로 "
            "내보냈으므로 DSV 로 열어 볼 수 있다. 보고서에는 MOPAC 최적화 구조에서 "
            "쟀다고 적는다."
        ),
        "caveats": [
            "PM6 는 반경험적 방법이다. 좌표는 추정이며 결정 구조가 아니다.",
            "홑분자를 따로 최적화한 구조다. 반응물이 만나 생기는 변형은 들어 있지 않다.",
            "접근성은 반응 속도가 아니다. 자리가 열려 있어도 전자적 이유로 느릴 수 있다.",
        ],
        "molecule_count": len(molecules),
        "measured_count": len(measured),
        "skipped_count": len(skipped),
        "site_count": site_total,
        "molecules": molecules,
    }
    path = write_json(tdir / "geom3d.json", payload)

    append_manifest(key, run_record(
        "s14_geom3d",
        status="ok" if measured else "failed",
        output=rel(path),
        measured=len(measured),
        skipped=len(skipped),
        sites=site_total,
    ))

    print(f"{rel(path)} 에 적었다.")
    print(f"분자 {len(molecules)} 개 중 {len(measured)} 개를 쟀고 "
          f"반응 자리 {site_total} 곳의 접근성을 냈다.")
    if skipped:
        print("건너뛴 분자:", file=sys.stderr)
        for m in skipped:
            print(f"    {m['label']}: {m['reason']}", file=sys.stderr)
    print(f"구조 파일은 {rel(pdb_dir)}/ 에 PDB 로 내보냈다. "
          "Discovery Studio Visualizer 로 열어 볼 수 있다.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except MissingResource as exc:
        print(f"필요한 것이 없다: {exc}", file=sys.stderr)
        sys.exit(2)
