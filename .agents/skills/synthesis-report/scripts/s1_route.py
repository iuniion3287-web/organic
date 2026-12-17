"""1단계 · 합성 경로 탐색 (AiZynthFinder)

모델: MolecularAI/aizynthfinder — https://github.com/MolecularAI/aizynthfinder
정책: 공개 USPTO expansion policy + ZINC stock (download_public_data 로 받은 자산)

입력  : targets.json 의 target SMILES
출력  : experiment/<key>/aizynth_routes.json   원본 경로 트리 (내용을 고치지 않는다)
        experiment/<key>/aizynth_stats.json    원본 통계
        experiment/<key>/route_reactions.json  단계별 반응 SMILES (요약, 원본과 분리)

해석 주의 (w12 근거)
- policy_probability 는 어떤 템플릿을 먼저 볼지에 대한 점수다. 수율도 성공확률도 아니다.
- state score R = 0.95*f + 0.05/(1+exp(d-4)) 는 stock 포함 비율과 단계 수의 함수다. 수율이 아니다.
- in_stock 은 출발물질 목록에 있다는 뜻이지 실시간 재고나 실험 성공의 보증이 아니다.
- 경로가 solved 로 나와도 조건·선택성·안전성은 별도 판단이다.

사용: python s1_route.py <target_key> [--iterations 100]
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    append_manifest,
    load_config,
    load_targets,
    package_version,
    rel,
    resolve,
    run_record,
    target_dir,
    write_json,
)


def collect_reactions(route: dict) -> list[dict]:
    """경로 트리에서 단계별 반응을 정방향 반응 SMILES 로 뽑는다.

    AiZynthFinder 의 트리는 역합성 방향이다. 한 reaction 노드의 자식(전구체)이
    반응물, 그 reaction 노드의 부모(mol)가 생성물이다.
    """
    steps: list[dict] = []

    def walk(mol_node: dict, depth: int) -> None:
        product = mol_node.get("smiles")
        for rxn in mol_node.get("children", []) or []:
            if rxn.get("type") != "reaction":
                continue
            precursors = [c for c in rxn.get("children", []) or [] if c.get("type") == "mol"]
            reactants = [c.get("smiles") for c in precursors]
            meta = rxn.get("metadata", {}) or {}
            steps.append(
                {
                    "retro_depth": depth,
                    "reaction_smiles": f"{'.'.join(reactants)}>>{product}",
                    "reactants": reactants,
                    "product": product,
                    "template_code": meta.get("template_code"),
                    "policy_probability": meta.get("policy_probability"),
                    "classification": meta.get("classification"),
                    "precursors_in_stock": [bool(c.get("in_stock")) for c in precursors],
                }
            )
            for c in precursors:
                walk(c, depth + 1)

    walk(route, 0)
    # 정방향 순서: 가장 깊은 역합성 단계가 실제로는 첫 반응이다.
    steps.sort(key=lambda s: -s["retro_depth"])
    for i, s in enumerate(steps, 1):
        s["forward_step"] = i
    return steps


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key")
    ap.add_argument("--iterations", type=int, default=100)
    ap.add_argument("--time-limit", type=int, default=300, help="초")
    ap.add_argument(
        "--select",
        choices=["first", "shortest", "cn_coupling"],
        default="first",
        help=(
            "주 경로를 고르는 규칙. "
            "first: 저장된 첫 경로. "
            "shortest: 단계 수가 가장 적은 경로. "
            "cn_coupling: 아릴 할라이드 + 아민 C-N 커플링 단계를 포함하는 가장 짧은 경로 "
            "(수율 모델의 학습 반응군이 그 반응이므로, 수율까지 비교하려면 이 규칙을 쓴다)."
        ),
    )
    ap.add_argument("--route-index", type=int, default=None, help="경로를 번호로 직접 지정한다")
    ap.add_argument("--seed", type=int, default=42, help="탐색 난수 시드. 같은 시드면 같은 경로가 나온다")
    args = ap.parse_args()

    targets = load_targets()
    if args.target_key not in targets:
        print(f"알 수 없는 target_key: {args.target_key}. 가능한 값: {sorted(targets)}", file=sys.stderr)
        return 2
    target = targets[args.target_key]
    out = target_dir(args.target_key)

    try:
        cfg = load_config()
        config_yml = resolve(cfg, "aizynth_config")
    except MissingResource as e:
        append_manifest(args.target_key, run_record("s1_route", status="failed", error=str(e)))
        print(f"중단: {e}", file=sys.stderr)
        return 1

    try:
        # 윈도우에서 aizynthfinder 를 먼저 불러오면 onnxruntime 의 DLL 이 잘못 올라가
        # 파이썬이 메시지 없이 죽는다(종료코드 139). 순서를 지켜 미리 불러둔다.
        import onnxruntime  # noqa: F401
        import rdkit  # noqa: F401

        from aizynthfinder.aizynthfinder import AiZynthFinder
    except ImportError as e:
        msg = (
            "aizynthfinder 를 불러올 수 없다. README.md 의 환경 설치를 먼저 끝낸다. "
            f"원본 오류: {e}"
        )
        append_manifest(args.target_key, run_record("s1_route", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1

    # MCTS 는 확률 탐색이라 시드를 고정하지 않으면 돌릴 때마다 경로가 달라진다.
    # 교수님이 같은 결과를 다시 얻을 수 있어야 하므로 시드를 고정하고 기록한다.
    import random as _random

    import numpy as _np

    _random.seed(args.seed)
    _np.random.seed(args.seed)

    finder = AiZynthFinder(configfile=str(config_yml))
    finder.stock.select("zinc")
    finder.expansion_policy.select("uspto")
    if "uspto" in finder.filter_policy.items:
        finder.filter_policy.select("uspto")
    finder.config.search.iteration_limit = args.iterations
    finder.config.search.time_limit = args.time_limit
    finder.target_smiles = target["smiles"]

    t0 = time.time()
    finder.tree_search()
    finder.build_routes()
    elapsed = time.time() - t0

    stats = finder.extract_statistics()
    routes = finder.routes.dicts or []

    write_json(out / "aizynth_routes.json", routes)
    write_json(out / "aizynth_stats.json", stats)

    if not routes:
        rec = run_record(
            "s1_route",
            status="failed",
            error="경로가 하나도 생성되지 않았다. 통계만 저장했다.",
            stats_file=rel(out / "aizynth_stats.json"),
        )
        append_manifest(args.target_key, rec)
        print("중단: 생성된 경로가 없다.", file=sys.stderr)
        return 1

    # 저장된 모든 경로를 단계 목록으로 펼쳐 따로 남긴다.
    # 보고서가 '왜 이 경로를 골랐는지'와 '다른 후보는 무엇이었는지'를 같이 말할 수 있어야 한다.
    all_steps = [collect_reactions(r) for r in routes]
    from s3_yield import classify_step  # 수율 모델의 적용 범위 판정과 같은 규칙을 쓴다

    alternatives = []
    for i, st in enumerate(all_steps):
        has_cn = any(classify_step(s["reactants"], s["product"])["in_training_reaction_class"] for s in st)
        alternatives.append(
            {
                "route_index": i,
                "n_steps": len(st),
                "contains_aryl_amination": has_cn,
                "min_policy_probability": min((s["policy_probability"] or 0) for s in st) if st else None,
                "steps": st,
            }
        )
    write_json(out / "route_alternatives.json", {
        "target": target["key"],
        "n_routes_saved": len(routes),
        "note": "AiZynthFinder 가 저장한 경로 전체. 주 경로 선택은 route_reactions.json 에 적었다.",
        "routes": alternatives,
    })

    if args.route_index is not None:
        chosen_index = args.route_index
        rule = f"--route-index {args.route_index} 로 직접 지정"
    elif args.select == "shortest":
        chosen_index = min(range(len(all_steps)), key=lambda i: len(all_steps[i]))
        rule = "단계 수가 가장 적은 경로"
    elif args.select == "cn_coupling":
        cands = [a for a in alternatives if a["contains_aryl_amination"]]
        if cands:
            # 1순위 단계 수가 적을 것, 2순위 가장 약한 단계의 정책 확률이 높을 것.
            # 둘째 기준이 없으면 같은 길이의 경로 중 아무거나 뽑혀 재현이 어려워진다.
            best = min(cands, key=lambda a: (a["n_steps"], -(a["min_policy_probability"] or 0)))
            chosen_index = best["route_index"]
            rule = (
                "아릴 할라이드 + 아민 C-N 커플링 단계를 포함하는 경로 중, 단계 수가 가장 적고 "
                "그 중 가장 약한 단계의 정책 확률이 가장 높은 경로. "
                "수율 모델(Yield-BERT, DRFP)의 학습 반응군이 그 반응이라, 이 경로를 골라야 수율까지 비교할 수 있다."
            )
        else:
            chosen_index = 0
            rule = "C-N 커플링을 포함한 경로가 없어 첫 경로를 그대로 썼다. 이 표적은 수율 모델 적용 밖이다."
    else:
        chosen_index = 0
        rule = "저장된 첫 경로. 점수 동점이 흔하므로 화학적 최선이라는 뜻은 아니다."

    chosen = routes[chosen_index]
    steps = all_steps[chosen_index]
    solved = [r for r in routes if r.get("metadata", {}).get("is_solved", True)]

    summary = {
        "target": target["key"],
        "target_name_ko": target["name_ko"],
        "target_smiles": target["smiles"],
        "model": {
            "name": "AiZynthFinder",
            "version": package_version("aizynthfinder"),
            "repository": "https://github.com/MolecularAI/aizynthfinder",
            "config": rel(config_yml),
            "expansion_policy": "uspto",
            "stock": "zinc",
        },
        "search": {
            "iterations_requested": args.iterations,
            "time_limit_s": args.time_limit,
            "random_seed": args.seed,
            "elapsed_s": round(elapsed, 3),
        },
        "route_selection": {
            "rule": args.select if args.route_index is None else "route_index",
            "chosen_route_index": chosen_index,
            "reason": rule,
            "n_routes_saved": len(routes),
            "alternatives_file": rel(out / "route_alternatives.json"),
            "caveat": "선택은 규칙에 따른 것이지 화학적으로 최선이라는 판정이 아니다.",
        },
        "steps": steps,
        "caveats": [
            "policy_probability 는 템플릿 우선순위 점수다. 수율이나 실험 성공확률이 아니다.",
            "in_stock 은 선택한 출발물질 목록에 있다는 뜻이며 실시간 재고가 아니다.",
            "경로 구조가 맞아도 조건·선택성·안전성은 이 단계에서 판정하지 않는다.",
        ],
        "source_files": {
            "routes": rel(out / "aizynth_routes.json"),
            "stats": rel(out / "aizynth_stats.json"),
        },
    }
    write_json(out / "route_reactions.json", summary)

    append_manifest(
        args.target_key,
        run_record(
            "s1_route",
            status="ok",
            model="AiZynthFinder " + str(package_version("aizynthfinder")),
            n_routes=stats.get("number_of_routes"),
            n_solved_routes=stats.get("number_of_solved_routes"),
            n_steps_chosen=len(steps),
            elapsed_s=round(elapsed, 3),
            outputs=[
                rel(out / "aizynth_routes.json"),
                rel(out / "aizynth_stats.json"),
                rel(out / "route_reactions.json"),
            ],
        ),
    )

    print(f"[{target['key']}] 경로 {stats.get('number_of_routes')}개 생성 / "
          f"solved {stats.get('number_of_solved_routes')}개 / 선택 경로 {len(steps)}단계 / {elapsed:.1f}s")
    for s in steps:
        print(f"  {s['forward_step']}. {s['reaction_smiles']}  (p={s['policy_probability']}, {s['classification']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
