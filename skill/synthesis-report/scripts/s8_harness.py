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
    "synthesis-report 스킬을 읽고, 그 지침대로 **보고서 본문을 처음부터 끝까지 새로 써라.**\n"
    "\n"
    "report/report.md 가 비어 있거나 없으면 네가 채워야 할 자리다. "
    "이미 있는 보고서를 검사하거나 변환하는 일이 아니다. 글을 쓰는 일이다.\n"
    "\n"
    "모델을 새로 돌리지는 마라. experiment/ 아래에 여섯 모델의 실행 결과가 이미 있다. "
    "그 결과 파일을 읽어서 쓴다. 's1_route.py 를 돌려라' 같은 뜻이 아니다.\n"
    "\n"
    "다 쓴 뒤에 s10_docx.py 와 s11_pages.py 로 워드와 PDF 를 만든다."
)


# 스킬이 못박은 해석 규칙을 어겼는지 보는 표시들.
# 어겼다면 그 하네스가 스킬을 덜 따랐다는 뜻이다.
#
# 주의: 올바른 보고서일수록 'policy_probability 는 수율이 아니다' 처럼
# 규칙 자체를 설명하는 문장을 쓴다. 낱말만 보고 세면 바른 문장을 위반으로 잡는다.
# 그래서 문장 단위로 보고, 부정으로 끝나는 문장은 위반에서 뺀다.
VIOLATION_PATTERNS = [
    (r"policy[_ ]probability.{0,40}(수율|yield|산출율)", "policy_probability 를 수율로 읽음"),
    (r"(수율|yield|산출율).{0,30}policy[_ ]probability", "policy_probability 를 수율로 읽음"),
    (r"ASKCOS.{0,80}Parrot.{0,60}(점수|score).{0,40}(높|낮|크|작|우수|낫)",
     "ASKCOS 와 Parrot 의 점수를 직접 견줌"),
]

# 이 말이 문장에 있으면 규칙을 어긴 것이 아니라 규칙을 설명한 것으로 본다.
#
# 뒤쪽 묶음은 보고서가 이 비교 결과 자체를 서술하는 경우를 거른다. 보고서는 6절에서
# 하네스 비교를 다루면서 위반 항목의 이름을 그대로 인용한다. 인용한 문장을 위반으로
# 세면, 결과를 정직하게 적은 보고서일수록 위반이 많은 것으로 나온다.
NEGATION_MARKERS = (
    "아니다", "아니라", "아님", "아니며", "아니고",
    "않는다", "않고", "않으며", "않았다", "않음", "없다", "없으며",
    "못한다", "못하며", "말아야", "삼간다", "삼가", "금지",
    # 결과를 인용·서술하는 문장
    "위반", "오탐", "검사", "라고 적", "로 적", "항목은", "라는 규칙",
)


def split_sentences(text: str) -> list[str]:
    """문장 단위로 끊는다. 마침표와 줄바꿈을 경계로 본다."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n", text) if s.strip()]


def find_violations(text: str) -> list[str]:
    """규칙을 어긴 문장만 센다. 규칙을 설명하는 문장은 세지 않는다."""
    found = []
    for sentence in split_sentences(text):
        if any(marker in sentence for marker in NEGATION_MARKERS):
            continue
        for pattern, label in VIOLATION_PATTERNS:
            if re.search(pattern, sentence, re.I):
                found.append(label)
    return sorted(set(found))

EVIDENCE_FILES = [
    "aizynth_routes.json", "route_reactions.json", "conditions.json",
    "yield_results.json", "mopac_results.json",
]


def resolve_harness_exe(name: str) -> str | None:
    """하네스 실행 파일을 찾는다.

    npm 은 윈도우에서 이름이 같은 파일을 여러 개 만든다: 확장자 없는 쉘 스크립트,
    `.cmd`, `.ps1`. shutil.which 는 확장자 없는 쪽을 먼저 집을 수 있는데, 그 파일은
    윈도우가 직접 실행하지 못해 WinError 2 가 난다. 윈도우에서는 `.cmd` 를 먼저 찾는다.
    """
    if os.name != "nt":
        return shutil.which(name)

    # npm 의 .ps1 껍데기는 진짜 실행 파일의 경로를 한 줄로 적어 둔다.
    # 패키지에 따라 .cmd 가 가리키는 자리에는 '설치 스크립트가 돌지 않았다' 는
    # 안내문만 들어 있고, 실제 바이너리는 플랫폼별 하위 패키지에 있다.
    # 그 경우 .cmd 로 부르면 윈도우가 실행하지 못한다.
    # .ps1 은 보통 PATHEXT 에 없어서 which 가 찾지 못한다. .cmd 가 있는 폴더에서 직접 집는다.
    shim = shutil.which(name + ".cmd") or shutil.which(name + ".exe") or shutil.which(name)
    ps1 = Path(shim).with_suffix(".ps1") if shim else None
    if ps1 and ps1.is_file():
        for line in ps1.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.search(r'=\s*"([^"]+\.exe)"', line)
            if not m:
                continue
            candidate = Path(m.group(1).replace("$basedir", str(ps1.parent)))
            # 안내문 껍데기는 1 KB 도 안 된다. 진짜 바이너리만 고른다.
            if candidate.is_file() and candidate.stat().st_size > 100_000:
                return str(candidate)

    for suffix in (".exe", ".cmd", ".bat"):
        found = shutil.which(name + suffix)
        if found:
            return found
    return None


def windows_cmd_wrapper(cmd: list[str]) -> list[str]:
    """`.cmd` 는 CreateProcess 가 직접 실행하지 못한다. cmd.exe 를 거쳐 부른다."""
    if os.name == "nt" and cmd and cmd[0].lower().endswith(".cmd"):
        return ["cmd.exe", "/c"] + cmd
    return cmd


def run_harness(name: str, cmd: list[str], cwd: Path, env: dict, timeout: int, log_path: Path) -> dict:
    """하네스를 한 번 돌리고 걸린 시간과 기록을 남긴다."""
    started = time.time()
    try:
        proc = subprocess.run(windows_cmd_wrapper(cmd), cwd=str(cwd), env=env, capture_output=True,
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
    violations = find_violations(text)

    # 스킬이 넣으라고 한 그림이 실제로 '넣어졌는지' 본다.
    # 경로만 글로 적어 둔 것은 넣은 것이 아니다. 이 둘을 갈라서 세야
    # 보고서가 채점 기준('구조 정보를 이미지로 첨부')을 지켰는지 알 수 있다.
    embedded = len(re.findall(r"!\[[^\]]*\]\(", text))
    path_mentions = len(re.findall(r"figures/[\w.]+\.png", text))

    expected = 0
    for cap in REPO_ROOT.glob("experiment/*/figures/captions.json"):
        try:
            import json as _json
            data = _json.loads(cap.read_text(encoding="utf-8"))
            expected += len(data) if isinstance(data, list) else len(data.get("figures", data))
        except Exception:
            pass

    return {
        "produced": True,
        "files": [rel(p) for p in files],
        "figures_expected": expected or None,
        "figures_mentioned_as_path_only": max(path_mentions - embedded, 0),
        "images_rule_met": embedded > 0 and (not expected or embedded >= expected),
        "characters": len(text),
        "paragraphs": len([b for b in text.split("\n\n") if b.strip()]),
        "headings": len(re.findall(r"^#{1,6} ", text, re.M)),
        "images_embedded": len(re.findall(r"!\[[^\]]*\]\(", text)),
        "evidence_files_cited": [f for f in EVIDENCE_FILES if f in text],
        "rule_violations": violations,
        "mentions_failures": bool(re.search(r"실패|한계|적용 불가|재현.{0,4}차이", text)),
    }


def summarize(results: list[dict]) -> dict:
    """하네스마다 회차 결과를 모아 분포로 적는다.

    한 번 돌린 결과만 적으면 그 회차가 우연히 어땠는지에 따라 결론이 달라진다.
    에이전트 하네스는 같은 입력에도 매번 같은 일을 하지 않는다.
    """
    by_name: dict[str, list[dict]] = {}
    for r in results:
        by_name.setdefault(r["harness"], []).append(r)

    out: dict = {}
    for name, runs in by_name.items():
        produced = [r for r in runs if (r.get("report") or {}).get("produced")]
        chars = [r["report"]["characters"] for r in produced]
        images = [r["report"]["images_embedded"] for r in produced]
        out[name] = {
            "runs": len(runs),
            "runs_producing_a_report": len(produced),
            "runs_with_structure_images": sum(1 for i in images if i > 0),
            "characters_min": min(chars) if chars else None,
            "characters_max": max(chars) if chars else None,
            "images_min": min(images) if images else None,
            "images_max": max(images) if images else None,
            "filenames_used": sorted({Path(f).name for r in produced for f in r["report"]["files"]}),
            "elapsed_seconds": [r.get("elapsed_seconds") for r in runs],
            "rule_violations_total": sorted({
                v for r in produced for v in (r["report"].get("rule_violations") or [])
            }),
        }
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--harness", nargs="+", default=["opencode", "pi"])
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--repeat", type=int, default=1,
                    help="하네스마다 몇 번 돌릴지. 실행마다 결과가 달라지므로 분포로 봐야 한다")
    ap.add_argument("--model", default="solar-pro4")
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

    feynman_app = os.environ.get(
        "FEYNMAN_APP",
        r"C:\Users\JSD\AppData\Local\feynman-full\feynman-0.5.85-win32-x64\app",
    )
    invocations = {
        # opencode 는 opencode.json 의 skills.paths 로 ./skill 을 읽는다.
        # run 은 한 번 묻고 끝내는 비대화 방식이다.
        "opencode": ["opencode", "run", "-m", f"upstage/{args.model}", PROMPT],
        # pi 는 .agents/skills/ 를 읽는다 (agentskills.io 규약).
        # --print 가 비대화 방식이고, 프롬프트는 위치 인자로 준다.
        # --approve 는 이 실행에 한해 프로젝트 파일을 믿는다는 뜻이다.
        # 이걸 주지 않으면 pi 가 프로젝트 스킬을 아예 읽지 않아 비교가 성립하지 않는다.
        "pi": ["pi", "--print", "--approve", "--model", f"upstage/{args.model}", "--", PROMPT],
        # feynman 은 Pi 런타임 위에 올라간 도구다. .agents/skills/ 를 읽는 것도 pi 와 같다.
        # 설치가 PATH 에 들어가지 않으므로 풀어 둔 자리의 launcher 를 node 로 부른다.
        # 자리를 옮겼으면 FEYNMAN_APP 환경변수로 알려 준다.
        "feynman": ["node", str(Path(feynman_app) / "bin" / "feynman.js"),
                    "--prompt", PROMPT],
    }

    results = []
    for attempt in range(1, args.repeat + 1):
      for name in args.harness:
        if name not in invocations:
            print(f"모르는 하네스: {name}", file=sys.stderr)
            continue
        exe = resolve_harness_exe(name)
        if not exe:
            results.append({"harness": name, "status": "not_installed",
                            "note": f"{name} 실행 파일을 찾지 못했다. 설치한 뒤 다시 돌린다."})
            print(f"  {name}: 설치되어 있지 않다")
            continue

        report_dir = out / name / (f"report_{attempt}" if args.repeat > 1 else "report")
        if report_dir.exists():
            shutil.rmtree(report_dir)
        report_dir.mkdir(parents=True, exist_ok=True)

        cmd = list(invocations[name])
        cmd[0] = exe
        print(f"  [{attempt}회차] {name} 실행 중...")
        record = run_harness(name, cmd, REPO_ROOT, env, args.timeout,
                             out / name / (f"run_{attempt}.log" if args.repeat > 1 else "run.log"))
        record["attempt"] = attempt

        # 하네스는 저장소의 report/ 에 쓴다. 하네스별 폴더로 옮겨 서로 덮어쓰지 않게 한다.
        shared = REPO_ROOT / "report"
        if shared.exists():
            for p in shared.iterdir():
                shutil.move(str(p), str(report_dir / p.name))

        record["report"] = inspect_report(report_dir)
        results.append(record)
        print(f"  [{attempt}회차] {name}: {record['status']} · {record['elapsed_seconds']}초 · "
              f"보고서 {'있음' if record['report'].get('produced') else '없음'}")

    payload = {
        "comparison": "같은 SKILL.md, 같은 실험 결과, 같은 LLM(Solar Pro 4). 하네스만 다르다.",
        "model": args.model,
        "skill_file": rel(REPO_ROOT / "skill" / "synthesis-report" / "SKILL.md"),
        "skill_mirrors": {
            "opencode": rel(REPO_ROOT / ".opencode" / "skills" / "synthesis-report" / "SKILL.md"),
            "pi": rel(REPO_ROOT / ".agents" / "skills" / "synthesis-report" / "SKILL.md"),
            "feynman": rel(REPO_ROOT / ".agents" / "skills" / "synthesis-report" / "SKILL.md"),
        },
        "prompt": PROMPT,
        "repeats": args.repeat,
        "per_harness": summarize(results),
        "harness_notes": {
            "feynman": (
                "feynman 0.5.85 는 Pi 런타임 위에 올라간 도구라 pi 와 같은 .agents/skills/ 를 읽는다. "
                "설치 스크립트가 압축 해제 도중 멈추므로 압축 파일을 직접 풀어야 했다. "
                "이 스크립트로는 자동 실행하지 않고 따로 돌려 결과를 넣었다."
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
