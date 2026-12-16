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
import os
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

ASKCOS_V2_ENDPOINT = "/api/v2/condition/FP"
ASKCOS_V1_ENDPOINT = "/api/v1/condition_cleaned"
KELVIN_OFFSET = 273.15


def _post(url: str, payload: dict, timeout: int = 300):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        text = resp.read().decode("utf-8")
    return json.loads(text)


def ask_askcos(base_url: str, rxn_smiles: str, n: int = 5) -> tuple[object, str]:
    """로컬 ASKCOS 컨테이너에 조건을 묻는다.

    v2(그래프/FP 신경망)를 먼저 부르고, 서버가 500 을 내면 v1 으로 내려간다.
    v2 가스텝마다 수 GB 를 올리기 때문에, 메모리가 모자란 기기에서는
    모델 가중치 복원이 ResourceExhaustedError 로 끊긴다. 그때도 조건을 지어내지 않고
    어느 판을 썼는지 결과에 적는다.

    돌려주는 값: (응답, 사용한 엔드포인트)
    """
    # 0.0.0.0 은 서버가 '모든 주소에서 받는다'는 뜻이지 접속할 주소가 아니다.
    # 리눅스는 눈감아 주지만 윈도우는 WinError 10049 로 막는다.
    base = base_url.rstrip("/").replace("//0.0.0.0:", "//127.0.0.1:")
    last_error = None
    for endpoint in (ASKCOS_V2_ENDPOINT, ASKCOS_V1_ENDPOINT):
        url = base + endpoint
        try:
            return _post(url, {"smiles": rxn_smiles, "n_conditions": n}), endpoint
        except urllib.error.HTTPError as e:
            last_error = f"{url} → HTTP {e.code}"
            continue
        except urllib.error.URLError as e:
            raise MissingResource(
                f"ASKCOS 조건 추천 서비스에 연결할 수 없다: {url}\n"
                f"원본 오류: {e}\n"
                "context_recommender 저장소에서 컨테이너를 먼저 띄운다 "
                "(scripts/download_trained_models.sh → scripts/serve_cpu_in_docker.sh)."
            ) from e
    raise MissingResource(
        f"ASKCOS 가 v2 와 v1 양쪽에서 응답하지 못했다. 마지막 오류: {last_error}\n"
        "컨테이너 기록을 본다: docker logs context_recommender"
    )


METAL_TOKENS = ("[Pd", "[Cu", "[Ni", "[Pt", "[Rh", "[Fe", "[Ru", "[Pd+", "[Cu+")
BASE_TOKENS = ("[Na+]", "[K+]", "[Cs+]", "[Li+]", "[OH-]", "[O-]", "O[Na]", "O[K]")
COMMON_SOLVENTS = {
    "Cc1ccccc1": "톨루엔", "CN(C)C=O": "DMF", "C1COCCO1": "1,4-다이옥세인",
    "CCO": "에탄올", "CO": "메탄올", "O": "물", "CC#N": "아세토나이트릴",
    "C1CCOC1": "THF", "CS(C)=O": "DMSO", "CCOCC": "다이에틸에터",
    "ClCCl": "다이클로로메테인", "CC(C)=O": "아세톤",
}


def classify_agent(smiles: str) -> str:
    """시약 SMILES 하나의 역할을 짚는다.

    ASKCOS v2 는 역할 칸을 반응물에만 채우고 시약에는 비워 둔다. 그래서 구조로 판정한다.
    전이금속이 있으면 촉매, 인(P)이 있으면 리간드, 흔한 용매 목록에 있으면 용매,
    알칼리 금속 양이온이나 알콕사이드/수산화물이 있으면 염기로 본다.
    어디에도 걸리지 않으면 'reagent' 로 둔다. 억지로 배정하지 않는다.
    """
    s = smiles or ""
    if any(t in s for t in METAL_TOKENS):
        return "catalyst"
    if "P(" in s:
        return "ligand"
    if s in COMMON_SOLVENTS:
        return "solvent"
    if any(t in s for t in BASE_TOKENS):
        return "base"
    return "reagent"


def _split_v1_reagent(reagent: str) -> tuple[str | None, str | None]:
    """v1 의 reagent 칸은 리간드와 염기가 '.' 로 붙어 나온다. 나눠서 역할을 붙인다.

    인화(P)가 들어간 조각은 리간드, 음이온성 조각(알콕사이드·탄산염 등)은 염기로 본다.
    판단이 서지 않으면 그대로 둔다. 추측해서 채우지 않는다.
    """
    if not reagent:
        return None, None
    ligand_parts, base_parts, other = [], [], []
    for frag in reagent.split("."):
        if not frag:
            continue
        if "P(" in frag or frag.startswith("P"):
            ligand_parts.append(frag)
        elif "[O-]" in frag or "[-]" in frag or any(x in frag for x in ("[Na+]", "[K+]", "[Cs+]", "[Li+]")):
            base_parts.append(frag)
        else:
            other.append(frag)
    ligand = ".".join(ligand_parts) or None
    base = ".".join(base_parts + other) or None
    return ligand, base


def normalize_askcos(raw, endpoint: str) -> list[dict]:
    """ASKCOS 응답을 보고서가 읽을 모양으로 정리한다.

    v2 는 {agents, temperature(켈빈), score} 꼴,
    v1 은 [온도(섭씨), 용매, 시약, 촉매] 꼴로 온다. 둘을 같은 모양으로 맞춘다.
    """
    out: list[dict] = []

    if endpoint == ASKCOS_V1_ENDPOINT:
        for row in raw or []:
            if not isinstance(row, list) or len(row) < 4:
                continue
            temp_c, solvent, reagent, catalyst = row[0], row[1], row[2], row[3]
            ligand, base = _split_v1_reagent(reagent or "")
            agents = []
            if catalyst:
                agents.append({"name": catalyst, "role": "catalyst", "amount": None})
            if ligand:
                agents.append({"name": ligand, "role": "ligand", "amount": None})
            if base:
                agents.append({"name": base, "role": "base/reagent", "amount": None})
            if solvent:
                agents.append({"name": solvent, "role": "solvent", "amount": None})
            out.append(
                {
                    "agents": agents,
                    "temperature_C": round(temp_c, 1) if isinstance(temp_c, (int, float)) else None,
                    "temperature_K": round(temp_c + KELVIN_OFFSET, 1) if isinstance(temp_c, (int, float)) else None,
                    "score": None,
                    "score_meaning": "v1 의 cleaned 응답은 점수를 돌려주지 않는다. 순서가 모델의 순위다.",
                    "model_version": "v1",
                }
            )
        return out

    results = raw.get("result") or raw.get("results") or raw if isinstance(raw, dict) else raw
    if isinstance(results, list) and results and isinstance(results[0], list):
        results = results[0]
    for r in results or []:
        if not isinstance(r, dict):
            continue
        temp_k = r.get("temperature")
        agents = []
        for a in r.get("agents") or []:
            name = a.get("smi_or_name")
            role = a.get("role")
            # v2 는 반응물에만 역할을 적는다. 반응물은 조건이 아니므로 뺀다.
            if (role or "").upper() == "REACTANT":
                continue
            agents.append(
                {
                    "name": name,
                    "role": role or classify_agent(name),
                    "role_source": "모델 응답" if role else "SMILES 구조로 판정",
                    "amount": a.get("amt"),
                }
            )
        out.append(
            {
                "agents": agents,
                "temperature_K": temp_k,
                "temperature_C": round(temp_k - KELVIN_OFFSET, 1) if isinstance(temp_k, (int, float)) else None,
                "score": r.get("score"),
                "score_meaning": "시약별 점수의 곱. 수율이 아니다.",
                "model_version": "v2",
            }
        )
    return out


def conda_env_environment(python_exe: Path) -> dict:
    """conda 환경의 python.exe 를 직접 부를 때 쓸 환경 변수.

    conda 환경을 '활성화' 하지 않고 python.exe 만 부르면, 그 환경의 DLL 폴더가
    PATH 에 없어서 C 확장이 import 될 때 'DLL load failed' 로 죽는다
    (xxhash, rdkit 같은 것들). activate 가 해 주는 일을 여기서 대신한다.
    """
    env = dict(os.environ)
    root = python_exe.parent
    dll_dirs = [
        root,
        root / "Library" / "mingw-w64" / "bin",
        root / "Library" / "usr" / "bin",
        root / "Library" / "bin",
        root / "Scripts",
        root / "bin",
    ]
    env["PATH"] = os.pathsep.join(str(d) for d in dll_dirs if d.is_dir()) + os.pathsep + env.get("PATH", "")
    env["CONDA_PREFIX"] = str(root)
    env.pop("PYTHONPATH", None)  # 다른 환경의 모듈이 섞이지 않게 한다
    return env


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
        env=conda_env_environment(python_exe),
    )
    (workdir / "parrot_stdout.log").write_text(proc.stdout + "\n--- stderr ---\n" + proc.stderr, encoding="utf-8")
    if proc.returncode != 0:
        raise MissingResource(
            f"Parrot 실행이 실패했다 (종료코드 {proc.returncode}). 기록: {rel(workdir / 'parrot_stdout.log')}"
        )

    if not outfile.exists():
        raise MissingResource(f"Parrot 결과 CSV 가 생기지 않았다: {rel(outfile)}")
    with outfile.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    # Parrot 은 반응 SMILES 를 각 반응 블록의 첫 행에만 적고, 나머지 후보 행(top-2 이하)은
    # 그 칸을 비워 둔다. 비워 둔 칸을 위에서 끌어내려 채워야 행이 어느 반응의 것인지 알 수 있다.
    current = ""
    for row in rows:
        if row.get("rxn_smiles"):
            current = row["rxn_smiles"]
        else:
            row["rxn_smiles"] = current
    return rows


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
        elif "solvent" in role and "solvent" not in picked:
            picked["solvent"] = name
    if top.get("temperature_C") is not None:
        picked["temperature_C"] = top["temperature_C"]
    picked["model_version"] = top.get("model_version")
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

    # 한 모델만 다시 돌릴 때(--skip-askcos 등) 지난번에 얻은 다른 모델의 결과를 잃지 않도록,
    # 이미 있는 conditions.json 을 먼저 읽어 둔다. 건너뛴 쪽은 그 값을 그대로 이어쓴다.
    previous = read_json(out / "conditions.json") if (out / "conditions.json").exists() else {}
    prev_steps = {s["forward_step"]: s for s in previous.get("steps", [])}
    prev_models = previous.get("models", {})

    askcos_raw: dict = {}
    askcos_by_step: dict[int, list[dict]] = {}
    askcos_error = None
    askcos_endpoint_used = None
    if not args.skip_askcos:
        for step in route["steps"]:
            n = step["forward_step"]
            try:
                raw, endpoint = ask_askcos(base_url, step["reaction_smiles"])
                askcos_endpoint_used = endpoint
                askcos_raw[str(n)] = {"endpoint": endpoint, "response": raw}
                askcos_by_step[n] = normalize_askcos(raw, endpoint)
                print(f"  ASKCOS {n}단계 조건 {len(askcos_by_step[n])}건 ({endpoint})")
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

    # Parrot 결과를 반응 블록 단위로 끊는다. 블록의 차례가 입력 반응의 차례다.
    parrot_blocks: list[list[dict]] = []
    seen_order: list[str] = []
    for row in parrot_rows:
        key = row.get("rxn_smiles", "")
        if key not in seen_order:
            seen_order.append(key)
            parrot_blocks.append([])
        parrot_blocks[seen_order.index(key)].append(row)

    steps_out = []
    for step in route["steps"]:
        n = step["forward_step"]
        prev = prev_steps.get(n, {})

        # 건너뛴 모델은 지난 결과를 그대로 쓴다. 돌린 모델만 새 값으로 바꾼다.
        if args.skip_askcos and prev.get("askcos", {}).get("conditions"):
            askcos_block = prev["askcos"]
        else:
            conds = askcos_by_step.get(n, [])
            askcos_block = {"conditions": conds, "error": askcos_error if not conds else None}

        if args.skip_parrot and prev.get("parrot", {}).get("rows"):
            parrot_block = prev["parrot"]
        else:
            # Parrot 은 입력 SMILES 를 자기 방식으로 정규화해서 돌려주므로 글자가 그대로 맞지 않는다
            # (반응물 순서가 바뀐다). 대신 넣은 순서가 그대로 유지되므로 블록 차례로 짝지운다.
            rows = parrot_blocks[n - 1] if n - 1 < len(parrot_blocks) else []
            parrot_block = {"rows": rows, "error": parrot_error if not rows else None}

        steps_out.append(
            {
                "forward_step": n,
                "reaction_smiles": step["reaction_smiles"],
                "askcos": askcos_block,
                "parrot": parrot_block,
                "for_yield_model": pick_for_yield_model(askcos_block.get("conditions") or []),
            }
        )

    payload = {
        "target": args.target_key,
        "models": {
            "askcos_context_recommender": {
                "repository": "https://gitlab.com/mlpds_mit/askcosv2/context_recommender",
                "endpoint": (base_url + askcos_endpoint_used) if askcos_endpoint_used else None,
                "model_version": "v2" if askcos_endpoint_used == ASKCOS_V2_ENDPOINT else
                                 ("v1" if askcos_endpoint_used else None),
                "version_note": (
                    "v2 를 먼저 부르고 서버가 500 을 내면 v1 으로 내려간다. "
                    "v2 는 단계마다 수 GB 를 올려서, 메모리가 모자란 기기에서는 가중치 복원이 끊긴다."
                ),
                "score_meaning": "v2 는 시약별 점수의 곱. v1 cleaned 응답은 점수가 없고 순서가 순위다. 어느 쪽도 수율이 아니다.",
                "temperature_unit": "v2 는 켈빈, v1 은 섭씨로 응답한다. 둘 다 섭씨를 함께 적었다.",
                "status": ("ok" if askcos_by_step
                           else (prev_models.get("askcos_context_recommender", {}).get("status", "failed")
                                 if args.skip_askcos else "failed")),
                "error": askcos_error,
            },
            "parrot": {
                "repository": "https://github.com/wangxr0526/Parrot",
                "score_meaning": "빔서치 순위 점수. 수율이 아니다.",
                "temperature": "공개 USPTO 설정은 온도를 예측하지 않는다.",
                "status": ("ok" if parrot_rows
                           else (prev_models.get("parrot", {}).get("status", "failed")
                                 if args.skip_parrot else "failed")),
                "error": parrot_error,
            },
        },
        "comparison_rule": "ASKCOS score 와 Parrot scores 는 정의가 다르다. 크기를 견주지 않는다.",
        "steps": steps_out,
        "source_files": {
            "route": rel(route_file),
            "askcos_raw": rel(out / "askcos_raw.json") if (out / "askcos_raw.json").exists() else None,
            "parrot_dir": rel(out / "parrot") if (out / "parrot").exists() else None,
        },
    }
    path = write_json(out / "conditions.json", payload)

    have_askcos = bool(askcos_by_step) or any(s["askcos"].get("conditions") for s in steps_out)
    have_parrot = bool(parrot_rows) or any(s["parrot"].get("rows") for s in steps_out)
    ok = have_askcos or have_parrot
    append_manifest(
        args.target_key,
        run_record(
            "s2_conditions",
            status="ok" if ok else "failed",
            askcos="ok" if have_askcos else f"failed: {askcos_error}",
            parrot="ok" if have_parrot else f"failed: {parrot_error}",
            outputs=[rel(path)],
        ),
    )
    def _mark(ran: bool, have: bool) -> str:
        if ran:
            return "성공" if have else "실패"
        return "이전 결과 유지" if have else "건너뜀(결과 없음)"

    print(f"[{args.target_key}] 조건 기록 {rel(path)} · "
          f"ASKCOS {_mark(not args.skip_askcos, have_askcos)} / "
          f"Parrot {_mark(not args.skip_parrot, have_parrot)}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
