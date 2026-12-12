"""7단계 · SynthEx 전략 기반 경로 설계 (Solar Pro 4)

모델: schwallergroup/synthex (submission 브랜치)
     https://github.com/schwallergroup/synthex

SynthEx 는 템플릿을 뒤지는 대신 LLM 다섯 역할(StrategyGenerator → RouteBuilder → Critic →
Editor → Analyst)이 전략을 세우고 경로를 짜는 방식이다. 반응의 유효성 검사와 파일 저장은
파이썬 쪽이 하고, LLM 은 제안만 한다.

이 과제의 조건
  submission 브랜치는 Gemini 전용이라 provider 가 Literal["gemini"] 로 묶여 있다.
  skill/synthesis-report/patches/synthex_solar/ 의 패치로 Solar 공급자를 더해
  내부 추론 LLM을 Solar Pro 4 로 돌린다. SynthEx 의 추론 논리는 건드리지 않는다.

하는 일
  1. AiZynthFinder 자산의 SHA-256 목록(외부 자산 매니페스트)을 만든다.
  2. provider: solar 설정 파일을 만든다.
  3. `synthex plan` 을 돌린다.
  4. 결과를 experiment/<표적키>/synthex_*.json 으로 옮겨 적는다.

사용: python s7_synthex.py <표적키> [--strategies 3] [--no-completion]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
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

AIZYNTH_ASSETS = [
    "uspto_model.onnx",
    "uspto_templates.csv.gz",
    "uspto_ringbreaker_model.onnx",
    "uspto_ringbreaker_templates.csv.gz",
    "uspto_filter_model.onnx",
    "zinc_stock.hdf5",
]


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def build_asset_manifest(aizynth_config: Path, dest: Path) -> Path:
    """SynthEx 가 요구하는 외부 자산 매니페스트. 경로와 SHA-256 을 적는다."""
    base = aizynth_config.parent
    assets = []
    for name in AIZYNTH_ASSETS:
        p = base / name
        if not p.is_file():
            raise MissingResource(f"AiZynthFinder 자산이 없다: {p}")
        assets.append({"identifier": name, "path": str(p), "sha256": sha256_of(p)})
    write_json(dest, {"format_version": "external-assets-1.0", "assets": assets})
    return dest


def build_solar_config(aizynth_config: Path, dest: Path, *, strategies: int, completion: bool,
                       manifest: Path | None, model: str) -> Path:
    """provider: solar 로 바꾼 설정. 나머지 값은 manuscript 기본값을 그대로 둔다."""
    lines = [
        "format_version: synthex-config-1.0",
        "profile: manuscript",
        "",
        "llm:",
        "  provider: solar",
        f"  model: {model}",
        "  use_vertex_ai: false",
        "  timeout_seconds: 600",
        "  max_attempts: 3",
        "  thinking_level: null",
        "",
        "agents:",
        f"  strategy_count: {strategies}",
        "  route_step_limit: 25",
        "  route_proposal_attempts: 3",
        "  edit_iteration_limit: 6",
        "  editor_turn_limit: 60",
        "  strategy_temperature: 0.1",
        "  route_temperature: 0.3",
        "  critic_temperature: 0.1",
        "  editor_temperature: 0.3",
        "  analyst_temperature: 0.3",
        "  strategy_thinking_level: null",
        "  route_thinking_level: medium",
        "  critic_thinking_level: medium",
        "  editor_thinking_level: medium",
        "  analyst_thinking_level: null",
        "",
        "completion:",
        f"  enabled: {'true' if completion else 'false'}",
    ]
    if completion:
        lines += [
            f"  aizynthfinder_config: {aizynth_config.as_posix()}",
            "  stocks: null",
            "  expansion_policies: null",
            "  filter_policies: null",
            "  budget:",
            "    max_transforms: 6",
            "    iteration_limit: 500",
            "    time_limit: 1200",
            "    return_first: true",
        ]
    else:
        lines += ["  aizynthfinder_config: null"]
    lines.append("")
    lines.append(
        f"external_asset_manifest: {manifest.as_posix()}" if manifest else "external_asset_manifest: null"
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest


def read_upstage_key(env_file: Path) -> str:
    """키 파일에서 UPSTAGE_API_KEY 만 꺼낸다. 값은 화면이나 기록에 남기지 않는다."""
    for line in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line.startswith("UPSTAGE_API_KEY"):
            _, _, value = line.partition("=")
            return value.strip().strip('"').strip("'")
    raise MissingResource(f"{env_file} 에 UPSTAGE_API_KEY 가 없다.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key")
    ap.add_argument("--strategies", type=int, default=3)
    ap.add_argument("--no-completion", action="store_true",
                    help="AiZynthFinder 로 잎 노드를 메우는 단계를 끈다")
    ap.add_argument("--model", default="solar-pro-4")
    args = ap.parse_args()

    targets = load_targets()
    if args.target_key not in targets:
        print(f"알 수 없는 target_key: {args.target_key}", file=sys.stderr)
        return 2
    target = targets[args.target_key]
    out = target_dir(args.target_key)

    try:
        cfg = load_config()
        synthex_root = resolve(cfg, "synthex_repo")
        uv_exe = resolve(cfg, "uv_exe")
        aizynth_config = resolve(cfg, "aizynth_config")
        key_file = resolve(cfg, "upstage_env_file")
    except MissingResource as e:
        append_manifest(args.target_key, run_record("s7_synthex", status="failed", error=str(e)))
        print(f"중단: {e}", file=sys.stderr)
        return 1

    if not (synthex_root / "src" / "synthex" / "integrations" / "solar.py").is_file():
        msg = (
            "SynthEx 에 Solar 공급자가 없다. 먼저 패치를 적용한다:\n"
            "  python skill/synthesis-report/patches/synthex_solar/apply_patch.py "
            f"--synthex-root {synthex_root}"
        )
        append_manifest(args.target_key, run_record("s7_synthex", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1

    work = out / "synthex"
    work.mkdir(parents=True, exist_ok=True)
    completion = not args.no_completion

    manifest = None
    if completion:
        print("외부 자산 SHA-256 계산 중 (zinc stock 이 커서 시간이 걸린다)...")
        manifest = build_asset_manifest(aizynth_config, work / "assets_manifest.json")

    config_path = build_solar_config(
        aizynth_config, work / "synthex.solar.yml",
        strategies=args.strategies, completion=completion, manifest=manifest, model=args.model,
    )

    # 키는 SynthEx 저장소 안의 .env 로만 전달한다. 우리 저장소에는 남기지 않는다.
    env_path = synthex_root / ".env"
    env_path.write_text(f"UPSTAGE_API_KEY={read_upstage_key(key_file)}\n", encoding="utf-8")

    run_dir = work / "run"
    if run_dir.exists():
        shutil.rmtree(run_dir)

    cmd = [
        str(uv_exe), "run", "--env-file", ".env", "synthex", "plan", target["smiles"],
        "--target-id", args.target_key,
        "--config", str(config_path),
        "--output", str(run_dir),
    ]
    print("실행:", " ".join(cmd[:6]), "...")
    proc = subprocess.run(cmd, cwd=str(synthex_root), capture_output=True, text=True, timeout=14400)
    log = work / "synthex_run.log"
    log.write_text(proc.stdout + "\n--- stderr ---\n" + proc.stderr, encoding="utf-8")

    if proc.returncode != 0:
        msg = f"SynthEx 실행 실패 (종료코드 {proc.returncode}). 기록: {rel(log)}"
        append_manifest(args.target_key, run_record(
            "s7_synthex", status="failed", error=msg,
            provider="solar", model=args.model, outputs=[rel(log)],
        ))
        print(f"중단: {msg}", file=sys.stderr)
        print(proc.stderr[-1500:], file=sys.stderr)
        return 1

    produced = sorted(p for p in run_dir.rglob("*.json")) if run_dir.exists() else []
    summary = {
        "target": args.target_key,
        "model": {
            "name": "SynthEx",
            "repository": "https://github.com/schwallergroup/synthex",
            "branch": "submission",
            "reasoning_llm": f"Solar {args.model} (Upstage)",
            "provider_patch": rel(Path("skill/synthesis-report/patches/synthex_solar")),
            "completion_with_aizynthfinder": completion,
            "strategy_count": args.strategies,
        },
        "caveats": [
            "SynthEx 는 LLM 이 경로를 제안하고 파이썬이 반응을 검사하는 구조다. 제안이 곧 검증은 아니다.",
            "thinking_level 은 Gemini 전용 매개변수라 Solar 로는 전달되지 않는다. 단계별 추론 강도 설정은 무시된다.",
            "AiZynthFinder 로 메운 잎 노드는 SynthEx 가 설계한 것이 아니라 템플릿 탐색 결과다.",
        ],
        "run_dir": rel(run_dir),
        "log": rel(log),
        "files": [rel(p) for p in produced],
    }
    path = write_json(out / "synthex_summary.json", summary)
    append_manifest(args.target_key, run_record(
        "s7_synthex", status="ok", provider="solar", model=args.model,
        n_files=len(produced), outputs=[rel(path), rel(run_dir)],
    ))
    print(f"[{args.target_key}] SynthEx 완료 · 결과 {len(produced)}개 파일 · {rel(run_dir)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
