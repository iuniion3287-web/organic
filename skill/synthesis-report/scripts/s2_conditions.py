"""2단계 · 반응 조건 예측 (ASKCOS v2 context_recommender, Parrot)

모델
  ASKCOS context_recommender
    https://gitlab.com/mlpds_mit/askcosv2/context_recommender
    로컬 컨테이너로 띄우고 JSON 을 주고받는다.
    출력: agents[{smi_or_name, role, amt}], temperature(켈빈), score
    score 는 시약별 점수의 곱이다. 수율이 아니다.
  Parrot
    https://github.com/wangxr0526/Parrot
    반응 SMILES 를 파일로 주면 CSV 로 조건을 돌려준다.
    출력 열: catalyst1, solvent1, solvent2, reagent1, reagent2, scores
    scores 는 빔서치 순위 점수다. 수율이 아니다.
    공개 USPTO 설정은 온도를 예측하지 않는다.

두 점수를 섞어 비교하지 않는다. 정의가 다른 수치다.
둘 다 실패하면 조건을 지어내지 않고 실패로 적는다.

사용:
  python s2_conditions.py <target_key>
  python s2_conditions.py <target_key> --skip-parrot
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    append_manifest,
    load_config,
    read_json,
    rel,
    resolve,
    run_record,
    target_dir,
    write_json,
)

ASKCOS_ENDPOINT = "/api/v2/condition/FP"
KELVIN_OFFSET = 273.15


def ask_askcos(base_url: str, rxn_smiles: str, n: int = 5) -> dict:
    """로컬 ASKCOS 컨테이너에 조건을 묻는다. 뜨지 않았으면 그대로 올린다."""
    url = base_url.rstrip("/") + ASKCOS_ENDPOINT
    body = json.dumps({"smiles": [rxn_smiles], "n_conditions": n}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        raise MissingResource(
            f"ASKCOS 조건 추천 서비스에 연결할 수 없다: {url}\n"
            f"원본 오류: {e}\n"
            "context_recommender 저장소에서 컨테이너를 먼저 띄운다 "
            "(scripts/download_trained_models.sh → scripts/serve_cpu_in_docker.sh)."
        ) from e


def normalize_askcos(raw: dict) -> list[dict]:
    """ASKCOS 응답을 보고서가 읽을 모양으로 정리한다. 온도는 켈빈으로 오므로 섭씨도 같이 적는다."""
    results = raw.get("result") or raw.get("results") or []
    if results and isinstance(results[0], list):
        results = results[0]
    out = []
    for r in results:
        temp_k = r.get("temperature")
        agents = r.get("agents") or []
        out.append(
            {
                "agents": [
                    {"name": a.get("smi_or_name"), "role": a.get("role"), "amount": a.get("amt")}
                    for a in agents
                ],
                "temperature_K": temp_k,
                "temperature_C": round(temp_k - KELVIN_OFFSET, 1) if isinstance(temp_k, (int, float)) else None,
                "score": r.get("score"),
                "score_meaning": "시약별 점수의 곱. 수율이 아니다.",
            }
        )
    return out


def run_parrot(parrot_repo: Path, python_exe: Path, rxns: list[str], workdir: Path) -> list[dict]:
    """Parrot inference.py 를 돌린다. 모델이 없으면 그대로 올린다."""
    workdir.mkdir(parents=True, exist_ok=True)
    infile = workdir / "parrot_input.txt"
    infile.write_text("\n".join(rxns) + "\n", encoding="utf-8")

    script = parrot_repo / "inference.py"
    if not script.exists():
        raise MissingResource(f"Parrot inference.py 가 없다: {script}")
    model_dir = parrot_repo / "outputs" / "Parrot_train_in_USPTO_Condition_enhance"
    if not model_dir.exists():
        raise MissingResource(
            f"Parrot 학습 모델이 없다: {model_dir}\n"
            "Parrot 저장소에서 `python preprocess_script/download_data.py` 로 먼저 내려받는다."
        )
    dataset_dir = parrot_repo / "dataset" / "source_dataset" / "USPTO_condition_final"
    if not dataset_dir.exists():
        raise MissingResource(
            f"Parrot 조건 라벨 사전이 없다: {dataset_dir}\n"
            "같은 download_data.py 가 USPTO_condition_final.zip 도 내려받는다."
        )

    outfile = workdir / "parrot_predicted_conditions.csv"
    proc = subprocess.run(
        [
            str(python_exe), str(script),
            "--gpu", "-1",  # CPU
            "--config_path", "configs/config_inference_use_uspto.yaml",
            "--input_path", str(infile),
            "--output_path", str(outfile),
            "--num_workers", "2",
        ],
        cwd=str(parrot_repo),
        capture_output=True,
        text=True,
        timeout=7200,
    )
    (workdir / "parrot_stdout.log").write_text(proc.stdout + "\n--- stderr ---\n" + proc.stderr, encoding="utf-8")
    if proc.returncode != 0:
        raise MissingResource(
            f"Parrot 실행이 실패했다 (종료코드 {proc.returncode}). 기록: {rel(workdir / 'parrot_stdout.log')}"
        )

    if not outfile.exists():
        raise MissingResource(f"Parrot 결과 CSV 가 생기지 않았다: {rel(outfile)}")
    with outfile.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pick_for_yield_model(askcos_conditions: list[dict]) -> dict:
    """수율 모델에 넣을 성분을 조건 예측에서 고른다.

    고른 근거를 함께 남긴다. 고를 수 없으면 빈 값을 돌려주고,
    수율 단계에서 학습 기본값을 쓴 사실이 그대로 기록되게 한다.
    """
    if not askcos_conditions:
        return {}
    top = askcos_conditions[0]
    picked: dict = {"source": "askcos_top1", "basis": "ASKCOS 점수 1순위 조건"}
    for a in top.get("agents", []):
        role = (a.get("role") or "").lower()
        name = a.get("name")
        if not name:
            continue
        if "catalyst" in role and "palladium_catalyst" not in picked:
            picked["palladium_catalyst"] = name
        elif "ligand" in role and "ligand" not in picked:
            picked["ligand"] = name
        elif ("base" in role or "reagent" in role) and "base" not in picked:
            picked["base"] = name
    return picked


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("target_key")
    ap.add_argument("--skip-parrot", action="store_true")
    ap.add_argument("--skip-askcos", action="store_true")
    args = ap.parse_args()

    out = target_dir(args.target_key)
    route_file = out / "route_reactions.json"
    if not route_file.exists():
        msg = f"경로 파일이 없다: {rel(route_file)}. s1_route.py 를 먼저 돌린다."
        append_manifest(args.target_key, run_record("s2_conditions", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1
    route = read_json(route_file)
    rxns = [s["reaction_smiles"] for s in route["steps"]]

    cfg = load_config()
    base_url = cfg.get("services", {}).get("askcos_context_url", "http://0.0.0.0:9901")

    askcos_raw: dict = {}
    askcos_by_step: dict[int, list[dict]] = {}
    askcos_error = None
    if not args.skip_askcos:
        for step in route["steps"]:
            n = step["forward_step"]
            try:
                raw = ask_askcos(base_url, step["reaction_smiles"])
                askcos_raw[str(n)] = raw
                askcos_by_step[n] = normalize_askcos(raw)
                print(f"  ASKCOS {n}단계 조건 {len(askcos_by_step[n])}건")
            except MissingResource as e:
                askcos_error = str(e)
                print(f"  ASKCOS {n}단계 실패", file=sys.stderr)
                break
    else:
        askcos_error = "--skip-askcos 로 건너뜀"

    if askcos_raw:
        write_json(out / "askcos_raw.json", askcos_raw)

    parrot_rows: list[dict] = []
    parrot_error = None
    if not args.skip_parrot:
        try:
            parrot_repo = resolve(cfg, "parrot_repo")
            parrot_py = resolve(cfg, "parrot_python", required=False)
            if parrot_py is None:
                raise MissingResource(
                    "config.json 의 paths.parrot_python 이 비어 있다. "
                    "Parrot 전용 파이썬 경로가 필요하다 (envs_cpu.yaml 로 만든 환경)."
                )
            parrot_rows = run_parrot(parrot_repo, parrot_py, rxns, out / "parrot")
            print(f"  Parrot 조건 {len(parrot_rows)}행")
        except MissingResource as e:
            parrot_error = str(e)
            print(f"  Parrot 실패: {e}", file=sys.stderr)
    else:
        parrot_error = "--skip-parrot 로 건너뜀"

    steps_out = []
    for step in route["steps"]:
        n = step["forward_step"]
        conds = askcos_by_step.get(n, [])
        steps_out.append(
            {
                "forward_step": n,
                "reaction_smiles": step["reaction_smiles"],
                "askcos": {"conditions": conds, "error": askcos_error if not conds else None},
                "parrot": {
                    "rows": [r for r in parrot_rows if r.get("rxn_smiles", "") == step["reaction_smiles"]]
                    or (parrot_rows[n - 1: n] if len(parrot_rows) >= n else []),
                    "error": parrot_error if not parrot_rows else None,
                },
                "for_yield_model": pick_for_yield_model(conds),
            }
        )

    payload = {
        "target": args.target_key,
        "models": {
            "askcos_context_recommender": {
                "repository": "https://gitlab.com/mlpds_mit/askcosv2/context_recommender",
                "endpoint": base_url + ASKCOS_ENDPOINT,
                "score_meaning": "시약별 점수의 곱. 수율이 아니다.",
                "temperature_unit": "켈빈으로 응답하므로 섭씨를 함께 적었다.",
                "status": "ok" if askcos_by_step else "failed",
                "error": askcos_error,
            },
            "parrot": {
                "repository": "https://github.com/wangxr0526/Parrot",
                "score_meaning": "빔서치 순위 점수. 수율이 아니다.",
                "temperature": "공개 USPTO 설정은 온도를 예측하지 않는다.",
                "status": "ok" if parrot_rows else "failed",
                "error": parrot_error,
            },
        },
        "comparison_rule": "ASKCOS score 와 Parrot scores 는 정의가 다르다. 크기를 견주지 않는다.",
        "steps": steps_out,
        "source_files": {
            "route": rel(route_file),
            "askcos_raw": rel(out / "askcos_raw.json") if askcos_raw else None,
            "parrot_dir": rel(out / "parrot") if parrot_rows else None,
        },
    }
    path = write_json(out / "conditions.json", payload)

    ok = bool(askcos_by_step) or bool(parrot_rows)
    append_manifest(
        args.target_key,
        run_record(
            "s2_conditions",
            status="ok" if ok else "failed",
            askcos="ok" if askcos_by_step else f"failed: {askcos_error}",
            parrot="ok" if parrot_rows else f"failed: {parrot_error}",
            outputs=[rel(path)],
        ),
    )
    print(f"[{args.target_key}] 조건 기록 {rel(path)} · ASKCOS {'성공' if askcos_by_step else '실패'} / "
          f"Parrot {'성공' if parrot_rows else '실패'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
