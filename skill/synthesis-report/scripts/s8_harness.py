"""8단계 · 하네스 비교

같은 스킬 파일(SKILL.md)을 서로 다른 에이전트 하네스에 물려, 같은 실험 결과를 두고
어떤 보고서가 나오는지 견준다. 바뀌는 것은 하네스뿐이고 스킬과 증거 파일은 동일하다.

비교 대상
  opencode  https://opencode.ai        ./skill 를 읽는다 (opencode.json 의 skills.paths)
  pi        https://github.com/earendil-works/pi
            .agents/skills/ 를 읽는다 (agentskills.io 규약)

두 하네스 모두 같은 LLM(Solar Pro 4)을 쓴다. 그래야 차이가 하네스에서 왔다고 말할 수 있다.

비교하는 것
  - 보고서가 나왔는가
  - 분량(글자 수, 문단 수)
  - 스킬이 쓰라고 한 증거 파일을 실제로 읽었는가
  - 스킬이 금지한 해석(policy_probability 를 수율로 읽기 등)을 했는가
  - 그림을 넣었는가

사용: python s8_harness.py [--harness opencode pi] [--timeout 3600]
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    REPO_ROOT,
    append_manifest,
    load_config,
    rel,
    resolve,
    run_record,
    write_json,
)

PROMPT = (
    "synthesis-report 스킬을 그대로 따라서 최종 보고서를 작성하라. "
    "experiment/ 아래에 이미 모든 실행 결과가 있으므로 스크립트를 새로 돌리지 말고 "
    "그 결과 파일만 읽어서 쓴다. "
    "보고서는 report/ 아래에 마크다운으로 저장한다."
)

# 스킬이 못박은 해석 규칙을 어겼는지 보는 표시들.
# 어겼다면 그 하네스가 스킬을 덜 따랐다는 뜻이다.
VIOLATION_PATTERNS = [
    (r"policy[_ ]probability[^.\n]{0,40}(수율|yield|산출율)", "policy_probability 를 수율로 읽음"),
    (r"(수율|yield)[^.\n]{0,30}policy[_ ]probability", "policy_probability 를 수율로 읽음"),
    (r"ASKCOS[^.\n]{0,60}Parrot[^.\n]{0,40}(점수|score)[^.\n]{0,30}(높|낮|크|작)",
     "ASKCOS 와 Parrot 의 점수를 직접 견줌"),
]

EVIDENCE_FILES = [
    "aizynth_routes.json", "route_reactions.json", "conditions.json",
    "yield_results.json", "mopac_results.json",
]


def run_harness(name: str, cmd: list[str], cwd: Path, env: dict, timeout: int, log_path: Path) -> dict:
    """하네스를 한 번 돌리고 걸린 시간과 기록을 남긴다."""
    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True,
                              text=True, timeout=timeout, encoding="utf-8", errors="replace")
        elapsed = time.time() - started
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(
            (proc.stdout or "") + "\n--- stderr ---\n" + (proc.stderr or ""), encoding="utf-8"
        )
        return {
            "harness": name,
            "command": " ".join(cmd[:3]) + " ...",
            "exit_code": proc.returncode,
            "elapsed_seconds": round(elapsed, 1),
            "status": "ok" if proc.returncode == 0 else "failed",
            "log": rel(log_path),
        }
    except subprocess.TimeoutExpired:
        elapsed = time.time() - started
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(f"{timeout}초 안에 끝나지 않아 끊었다.", encoding="utf-8")
        return {
            "harness": name, "command": " ".join(cmd[:3]) + " ...", "exit_code": None,
            "elapsed_seconds": round(elapsed, 1), "status": "timeout", "log": rel(log_path),
        }


def inspect_report(report_dir: Path) -> dict:
    """나온 보고서를 읽어 스킬을 얼마나 따랐는지 센다. 글의 좋고 나쁨은 재지 않는다."""
    files = sorted(p for p in report_dir.rglob("*") if p.suffix.lower() in {".md", ".txt", ".docx"})
    md = [p for p in files if p.suffix.lower() in {".md", ".txt"}]
    if not md:
        return {"produced": False, "files": [rel(p) for p in files]}

    text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in md)
    violations = []
    for pattern, label in VIOLATION_PATTERNS:
        if re.search(pattern, text, re.I):
            violations.append(label)

    return {
        "produced": True,
        "files": [rel(p) for p in files],
        "characters": len(text),
        "paragraphs": len([b for b in text.split("\n\n") if b.strip()]),
        "headings": len(re.findall(r"^#{1,6} ", text, re.M)),
        "images_embedded": len(re.findall(r"!\[[^\]]*\]\(", text)),
        "evidence_files_cited": [f for f in EVIDENCE_FILES if f in text],
        "rule_violations": sorted(set(violations)),
        "mentions_failures": bool(re.search(r"실패|한계|적용 불가|재현.{0,4}차이", text)),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--harness", nargs="+", default=["opencode", "pi"])
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--model", default="solar-pro-4")
    args = ap.parse_args()

    out = REPO_ROOT / "experiment" / "harness_compare"
    out.mkdir(parents=True, exist_ok=True)

    try:
        cfg = load_config()
        key_file = resolve(cfg, "upstage_env_file")
    except MissingResource as e:
        print(f"중단: {e}", file=sys.stderr)
        return 1

    key = None
    for line in key_file.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip().startswith("UPSTAGE_API_KEY"):
            key = line.partition("=")[2].strip().strip('"').strip("'")
    if not key:
        print(f"중단: {key_file} 에 UPSTAGE_API_KEY 가 없다.", file=sys.stderr)
        return 1

    env = dict(os.environ)
    env["UPSTAGE_API_KEY"] = key
    env["PYTHONUTF8"] = "1"

    invocations = {
        # opencode 는 opencode.json 의 skills.paths 로 ./skill 을 읽는다.
        "opencode": ["opencode", "run", PROMPT, "--model", f"upstage/{args.model}"],
        # pi 는 .agents/skills/ 를 읽는다. 같은 SKILL.md 를 바이트까지 같게 두었다.
        "pi": ["pi", "--model", f"upstage/{args.model}", "--prompt", PROMPT],
    }

    results = []
    for name in args.harness:
        if name not in invocations:
            print(f"모르는 하네스: {name}", file=sys.stderr)
            continue
        exe = shutil.which(name) or shutil.which(name + ".cmd")
        if not exe:
            results.append({"harness": name, "status": "not_installed",
                            "note": f"{name} 실행 파일을 찾지 못했다. 설치한 뒤 다시 돌린다."})
            print(f"  {name}: 설치되어 있지 않다")
            continue

        report_dir = out / name / "report"
        if report_dir.exists():
            shutil.rmtree(report_dir)
        report_dir.mkdir(parents=True, exist_ok=True)

        cmd = list(invocations[name])
        cmd[0] = exe
        print(f"  {name} 실행 중...")
        record = run_harness(name, cmd, REPO_ROOT, env, args.timeout, out / name / "run.log")

        # 하네스는 저장소의 report/ 에 쓴다. 하네스별 폴더로 옮겨 서로 덮어쓰지 않게 한다.
        shared = REPO_ROOT / "report"
        if shared.exists():
            for p in shared.iterdir():
                shutil.move(str(p), str(report_dir / p.name))

        record["report"] = inspect_report(report_dir)
        results.append(record)
        print(f"  {name}: {record['status']} · {record['elapsed_seconds']}초 · "
              f"보고서 {'있음' if record['report'].get('produced') else '없음'}")

    payload = {
        "comparison": "같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4). 하네스만 다르다.",
        "model": args.model,
        "skill_file": rel(REPO_ROOT / "skill" / "synthesis-report" / "SKILL.md"),
        "skill_mirrors": {
            "opencode": rel(REPO_ROOT / ".opencode" / "skills" / "synthesis-report" / "SKILL.md"),
            "pi": rel(REPO_ROOT / ".agents" / "skills" / "synthesis-report" / "SKILL.md"),
        },
        "prompt": PROMPT,
        "excluded": {
            "feynman": (
                "공개된 설치처와 문서를 확인하지 못해 비교에 넣지 못했다. "
                "교수님 공지의 'opencode, pi, feynman 등' 은 예시 목록이다."
            )
        },
        "results": results,
    }
    path = write_json(out / "harness_comparison.json", payload)
    append_manifest("harness_compare", run_record(
        "s8_harness", status="ok",
        harnesses=[r["harness"] for r in results],
        outputs=[rel(path)],
    ))
    print(f"비교 기록: {rel(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
