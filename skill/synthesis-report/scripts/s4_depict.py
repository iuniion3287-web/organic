"""4단계 · 구조 그림 생성 (RDKit)

보고서에 넣을 그림을 만든다. 그림은 계산 결과가 아니라 이미 저장된 경로 파일을 그대로 그린 것이다.
없는 단계를 그리지 않고, 그린 그림마다 어느 파일의 어느 단계에서 왔는지 캡션에 적는다.

만드는 것
  figures/target.png                표적 분자
  figures/step<N>_reaction.png      단계별 반응식 (반응물 -> 생성물)
  figures/route_overview.png        경로 전체 한 장
  figures/captions.json             그림마다 원본 상대경로와 단계 번호

사용: python s4_depict.py <target_key>
"""
from __future__ import annotations

import argparse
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


def draw_molecule(smiles: str, path: Path, legend: str = "", size=(500, 400)) -> bool:
    from rdkit import Chem
    from rdkit.Chem import Draw
    from rdkit.Chem.Draw import rdMolDraw2D

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return False
    Chem.rdDepictor.Compute2DCoords(mol)
    d = rdMolDraw2D.MolDraw2DCairo(*size)
    d.drawOptions().legendFontSize = 18
    rdMolDraw2D.PrepareAndDrawMolecule(d, mol, legend=legend)
    d.FinishDrawing()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(d.GetDrawingText())
    return True


def draw_reaction(rxn_smiles: str, path: Path, size=(1100, 320)) -> bool:
    from rdkit.Chem import rdChemReactions
    from rdkit.Chem.Draw import rdMolDraw2D

    rxn = rdChemReactions.ReactionFromSmarts(rxn_smiles, useSmiles=True)
    if rxn is None:
        return False
    d = rdMolDraw2D.MolDraw2DCairo(*size)
    d.DrawReaction(rxn)
    d.FinishDrawing()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(d.GetDrawingText())
    return True


def draw_grid(entries: list[tuple[str, str]], path: Path, per_row=3, size=(380, 320)) -> bool:
    """(SMILES, 설명) 목록을 한 장으로. 경로 전체를 한눈에 보이게 쓴다."""
    from rdkit import Chem
    from rdkit.Chem import Draw

    mols, legends = [], []
    for smi, legend in entries:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            continue
        Chem.rdDepictor.Compute2DCoords(m)
        mols.append(m)
        legends.append(legend)
    if not mols:
        return False
    img = Draw.MolsToGridImage(
        mols, molsPerRow=per_row, subImgSize=size, legends=legends, useSVG=False, returnPNG=True
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(img if isinstance(img, bytes) else img.data)
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key")
    args = ap.parse_args()

    targets = load_targets()
    if args.target_key not in targets:
        print(f"알 수 없는 target_key: {args.target_key}", file=sys.stderr)
        return 2
    target = targets[args.target_key]
    out = target_dir(args.target_key)
    figs = out / "figures"

    route_file = out / "route_reactions.json"
    if not route_file.exists():
        msg = f"경로 파일이 없다: {rel(route_file)}. s1_route.py 를 먼저 돌린다."
        append_manifest(args.target_key, run_record("s4_depict", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1
    route = read_json(route_file)

    captions: list[dict] = []

    p = figs / "target.png"
    if draw_molecule(target["smiles"], p, legend=f"{target['name_ko']} ({target['name_en']})", size=(620, 480)):
        captions.append(
            {
                "file": rel(p),
                "caption": f"표적 분자 {target['name_ko']} ({target['name_en']}), PubChem CID {target['pubchem_cid']}",
                "source": rel(Path("skill/synthesis-report/references/targets.json")),
                "drawn_from_smiles": target["smiles"],
            }
        )

    overview = []
    for step in route["steps"]:
        n = step["forward_step"]
        p = figs / f"step{n}_reaction.png"
        if draw_reaction(step["reaction_smiles"], p):
            captions.append(
                {
                    "file": rel(p),
                    "caption": (
                        f"{n}단계 반응식. 템플릿 분류 {step.get('classification') or '미분류'}, "
                        f"정책 확률 {step.get('policy_probability')} "
                        f"(정책 확률은 템플릿 우선순위 점수이며 수율이 아니다)"
                    ),
                    "source": rel(route_file),
                    "forward_step": n,
                    "drawn_from_smiles": step["reaction_smiles"],
                }
            )
        for i, r in enumerate(step["reactants"], 1):
            in_stock = step["precursors_in_stock"][i - 1] if i - 1 < len(step["precursors_in_stock"]) else None
            overview.append((r, f"{n}단계 반응물 {i}" + (" · 구입 가능 목록에 있음" if in_stock else "")))
    if route["steps"]:
        overview.append((route["steps"][-1]["product"], "최종 생성물"))

    p = figs / "route_overview.png"
    if draw_grid(overview, p):
        captions.append(
            {
                "file": rel(p),
                "caption": "경로에 등장하는 모든 분자. '구입 가능 목록에 있음'은 ZINC 재고 목록 기준이며 실시간 재고가 아니다.",
                "source": rel(route_file),
            }
        )

    path = write_json(figs / "captions.json", {"target": args.target_key, "figures": captions})
    append_manifest(
        args.target_key,
        run_record("s4_depict", status="ok", n_figures=len(captions), outputs=[rel(figs), rel(path)]),
    )
    print(f"[{args.target_key}] 그림 {len(captions)}장 · {rel(figs)}")
    for c in captions:
        print(f"  {c['file']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
