"""9단계 · 결과 모으기

여섯 모델의 실행 결과를 한 파일로 모은다. 보고서를 쓰는 쪽이 파일을 여럿 뒤지지 않고
한 곳에서 전체 그림을 보게 하려는 것이다. 수치를 새로 계산하지 않는다.
각 단계가 남긴 값을 그대로 옮기고, 출처 파일 경로를 함께 적는다.

SynthEx 처럼 같은 설정으로 여러 번 돌린 단계는 회차별 결과를 모두 세어 분포로 적는다.
한 번의 실행만 적으면 그 회차가 우연히 어땠는지에 따라 결론이 달라진다.

사용: python s9_summary.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    REPO_ROOT,
    append_manifest,
    load_targets,
    read_json,
    rel,
    run_record,
    target_dir,
    write_json,
)


def collect_synthex(out: Path, key: str) -> dict:
    """회차별 SynthEx 결과를 모아 분포로 적는다."""
    files = sorted(out.glob("synthex_summary*.json"))
    if not files:
        return {"status": "not_run", "attempts": 0}

    attempts = []
    for f in files:
        d = read_json(f)
        ro = d.get("routes_outcome") or {}
        attempts.append({
            "file": rel(f),
            "status": d.get("status"),
            "stages_completed": d.get("stages_completed"),
            "stage_failed": d.get("stage_failed"),
            "n_strategies": len(d.get("strategies_generated") or []),
            "routes_with_steps": ro.get("routes_with_steps"),
            "routes_returned_empty": ro.get("routes_returned_empty"),
            "proposals_rejected": ro.get("proposals_rejected"),
        })

    # 단계가 든 경로가 나왔다면 그 내용을 그대로 싣는다.
    # SynthEx 의 검사는 그래프 조작이 유효한지를 볼 뿐이라, 검사를 통과한 경로도
    # 표적에 없는 작용기를 다룰 수 있다. 판단은 읽는 쪽이 하도록 원문을 남긴다.
    produced_routes = []
    for a in attempts:
        if not (a["routes_with_steps"] or 0):
            continue
        run_dir = Path(REPO_ROOT / a["file"]).parent / "synthex" / (
            "run_" + a["file"].rsplit("_", 1)[-1].replace(".json", "")
        )
        routes_file = run_dir / "routes.json"
        if not routes_file.exists():
            continue
        for item in read_json(routes_file):
            steps_ = (item.get("route") or {}).get("steps") or []
            if steps_:
                produced_routes.append({
                    "attempt_file": a["file"],
                    "strategy": item.get("strategy"),
                    "n_steps": len(steps_),
                    "step_descriptions": [s.get("description") for s in steps_],
                })

    usable = sum(1 for a in attempts if (a["routes_with_steps"] or 0) > 0)
    reached_routes = sum(1 for a in attempts if "routes" in (a["stages_completed"] or []))
    sample = next((read_json(Path(REPO_ROOT / a["file"])).get("strategies_generated")
                   for a in attempts if a["n_strategies"]), [])

    return {
        "status": "ok" if usable else "partial",
        "attempts": len(attempts),
        "attempts_reaching_route_stage": reached_routes,
        "attempts_with_a_usable_route": usable,
        "per_attempt": attempts,
        "routes_produced": produced_routes,
        "routes_caveat": (
            "SynthEx 가 통과시킨 경로라도 화학적으로 맞다는 뜻은 아니다. "
            "SynthEx 는 결합 조작이 그래프에서 유효한지를 볼 뿐이다. "
            "경로가 말하는 작용기가 표적 분자에 실제로 있는지 직접 확인한다."
        ),
        "strategies_example": sample[:4],
        "reading": (
            f"같은 설정으로 {len(attempts)}회 돌렸다. 전략 단계는 매번 통과했고, "
            f"단계가 든 경로를 얻은 것은 {usable}회다. "
            "LLM 이 경로를 짜므로 회차마다 결과가 다르다. 한 회차만 보고 결론 내지 않는다."
        ),
    }


def main() -> int:
    targets = load_targets()
    per_target = {}

    for key, target in targets.items():
        out = target_dir(key)
        if not out.is_dir():
            continue

        route = read_json(out / "route_reactions.json") if (out / "route_reactions.json").exists() else {}
        stats = read_json(out / "aizynth_stats.json") if (out / "aizynth_stats.json").exists() else {}
        conds = read_json(out / "conditions.json") if (out / "conditions.json").exists() else {}
        yields = read_json(out / "yield_results.json") if (out / "yield_results.json").exists() else {}
        mopac = read_json(out / "mopac_results.json") if (out / "mopac_results.json").exists() else {}

        steps = []
        cond_by_step = {s["forward_step"]: s for s in conds.get("steps", [])}
        yield_by_step = {s["forward_step"]: s for s in yields.get("steps", [])}

        for s in route.get("steps", []):
            n = s["forward_step"]
            c = cond_by_step.get(n, {})
            y = yield_by_step.get(n, {})
            askcos_top = (c.get("askcos", {}).get("conditions") or [{}])[0]
            parrot_top = (c.get("parrot", {}).get("rows") or [{}])[0]

            steps.append({
                "forward_step": n,
                "reaction_smiles": s.get("reaction_smiles"),
                "classification": s.get("classification"),
                "policy_probability": s.get("policy_probability"),
                "policy_probability_meaning": "템플릿 우선순위 점수. 수율이 아니다.",
                "askcos": {
                    "model_version": askcos_top.get("model_version"),
                    "temperature_C": askcos_top.get("temperature_C"),
                    "agents": askcos_top.get("agents"),
                },
                "parrot": {
                    "catalyst": parrot_top.get("catalyst1"),
                    "solvent": parrot_top.get("solvent1"),
                    "reagent": parrot_top.get("reagent1"),
                    "score": parrot_top.get("scores"),
                    "score_meaning": "빔서치 순위 점수. ASKCOS 점수와 견주지 않는다.",
                    "temperature": "공개 USPTO 설정은 온도를 예측하지 않는다.",
                },
                "yield": {
                    "applicable": y.get("applicable_as_yield_prediction"),
                    "yield_bert_percent": (y.get("models", {}).get("yield_bert", {})
                                           .get("raw_model_output_percent")),
                    "drfp_percent": (y.get("models", {}).get("drfp_xgboost", {})
                                     .get("raw_model_output_percent")),
                    "condition_source_by_component": (y.get("condition_components_used", {})
                                                      .get("source_by_component")),
                },
            })

        per_target[key] = {
            "name_en": target.get("name_en"),
            "smiles": target.get("smiles"),
            "role": target.get("role"),
            "route": {
                "n_steps": len(steps),
                "routes_found": stats.get("number_of_routes"),
                "routes_solved": stats.get("number_of_solved_routes"),
                "search_time_s": stats.get("search_time"),
            },
            "steps": steps,
            "synthex": collect_synthex(out, key),
            "mopac": mopac.get("molecules") if isinstance(mopac, dict) else None,
            "sources": {
                "route": rel(out / "route_reactions.json"),
                "conditions": rel(out / "conditions.json"),
                "yields": rel(out / "yield_results.json"),
                "mopac": rel(out / "mopac_results.json"),
                "figures": rel(out / "figures" / "captions.json"),
            },
        }

    harness_file = REPO_ROOT / "experiment" / "harness_compare" / "harness_comparison.json"
    payload = {
        "note": "각 단계가 남긴 값을 옮겨 적은 것이다. 여기서 새로 계산한 수치는 없다.",
        "targets": per_target,
        "validation": {
            "yield_models": rel(REPO_ROOT / "experiment" / "yield_validation" / "yield_validation.json"),
            "mopac": rel(REPO_ROOT / "experiment" / "mopac_validation" / "mopac_validation.json"),
        },
        "harness_comparison": rel(harness_file) if harness_file.exists() else None,
    }
    path = write_json(REPO_ROOT / "experiment" / "summary.json", payload)
    append_manifest("summary", run_record("s9_summary", status="ok",
                                          n_targets=len(per_target), outputs=[rel(path)]))

    for key, t in per_target.items():
        sx = t["synthex"]
        print(f"[{key}] 경로 {t['route']['n_steps']}단계 · "
              f"SynthEx {sx['attempts_with_a_usable_route']}/{sx['attempts']}회 경로 확보")
    print(f"모음 파일: {rel(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
