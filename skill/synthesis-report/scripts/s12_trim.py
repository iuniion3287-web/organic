"""12단계 · 쪽수를 넘으면 절 단위로 줄인다

왜 절 단위인가
  지침에 '본문 14,500자 안' 이라고 적어 두어도 모델은 넘긴다. 긴 지침 속의 숫자 하나는
  글을 쓰는 동안 잊히기 때문이다.
  그렇다고 다 쓴 뒤 '6쪽 줄여라' 고 한 번에 시켜도 줄지 않는다. 대상이 너무 커서
  모델이 줄이는 대신 다시 쓰고, 다시 쓰면 대개 길이가 그대로이거나 늘어난다.
  실제로 표를 제한했더니 표에 있던 값이 줄글로 옮겨가 글자 수가 늘었다.

  그래서 한 번에 한 절만 다룬다. '3절이 2,400자인데 1,800자로 줄여라' 는
  대상이 눈에 들어오는 크기의 일이고, 이건 지키게 하기가 훨씬 쉽다.

사람이 보고서 본문을 손대지 않는다는 조건은 그대로다. 줄이는 것도 하네스가 한다.
무엇부터 줄이고 무엇은 건드리지 않는지는 SKILL.md 가 정한다.

사용: python s12_trim.py [--limit 20] [--max-rounds 2] [--harness opencode]
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    REPO_ROOT,
    append_manifest,
    load_config,
    read_json,
    rel,
    resolve,
    run_record,
    write_json,
)
from s8_harness import resolve_harness_exe, windows_cmd_wrapper  # noqa: E402

# SKILL.md 의 절별 예산과 같은 값이다. 한쪽을 고치면 다른 쪽도 고친다.
SECTION_BUDGETS = {
    "1": 1300, "2": 3300, "3": 2400, "4": 2400, "5": 3100, "6": 1500, "7": 500,
}

TRIM_ONE_SECTION = (
    "report/report.md 의 '{title}' 절만 줄여라.\n"
    "지금 그 절은 {chars}자이고, {target}자까지 줄여야 한다. {over}자를 덜어내는 것이다.\n"
    "\n"
    "지켜야 할 것:\n"
    "- 그 절만 고친다. 다른 절은 한 글자도 건드리지 마라.\n"
    "- 절 제목은 그대로 둔다. 절을 통째로 지우지 마라.\n"
    "- 그림(![...](...)), 근거 파일 경로, 실패 기록은 남긴다. 이것들은 줄이는 대상이 아니다.\n"
    "- 같은 말을 되풀이한 자리, 수치를 글줄로 길게 늘어놓은 자리, 본문에 길게 적은 "
    "SMILES 와 구조식부터 덜어낸다.\n"
    "- 새로 조사하거나 다른 파일을 읽지 마라. 이미 쓰인 글만 줄인다.\n"
    "\n"
    "다 줄인 뒤 report/report.md 를 덮어써라."
)


def split_sections(text: str) -> list[tuple[str, str]]:
    """'## ' 로 시작하는 제목을 경계로 끊는다. 머리말은 제목 없는 조각으로 둔다."""
    parts = re.split(r"^(## .*)$", text, flags=re.M)
    out: list[tuple[str, str]] = []
    if parts[0].strip():
        out.append(("", parts[0]))
    for i in range(1, len(parts), 2):
        out.append((parts[i].strip(), parts[i + 1]))
    return out


def section_number(title: str) -> str:
    m = re.match(r"##\s*(\d+)", title)
    return m.group(1) if m else ""


def measure(limit: int) -> dict:
    """현재 보고서를 워드로 변환해 쪽수를 잰다."""
    py = sys.executable
    here = Path(__file__).parent
    for script, extra in (("s10_docx.py", []), ("s11_pages.py", ["--limit", str(limit)])):
        subprocess.run([py, str(here / script), *extra], cwd=str(REPO_ROOT),
                       capture_output=True, text=True, timeout=1800)
    count_file = REPO_ROOT / "report" / "page_count.json"
    if not count_file.exists():
        raise MissingResource("쪽수를 재지 못했다. s11_pages.py 가 워드를 못 띄웠을 수 있다.")
    return read_json(count_file)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--max-rounds", type=int, default=2)
    ap.add_argument("--harness", default="opencode")
    ap.add_argument("--model", default="solar-pro4")
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()

    source = REPO_ROOT / "report" / "report.md"
    if not source.is_file():
        print(f"중단: 보고서가 없다: {rel(source)}", file=sys.stderr)
        return 1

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

    exe = resolve_harness_exe(args.harness)
    if not exe:
        print(f"중단: {args.harness} 실행 파일을 찾지 못했다.", file=sys.stderr)
        return 1

    env = dict(os.environ)
    env["UPSTAGE_API_KEY"] = key
    env["PYTHONUTF8"] = "1"

    state = measure(args.limit)
    print(f"처음: {state['pages']}쪽 (제한 {args.limit}쪽), 본문 {len(source.read_text(encoding='utf-8'))}자")

    attempts: list[dict] = []
    for round_no in range(1, args.max_rounds + 1):
        if state["pages"] <= args.limit:
            break

        text = source.read_text(encoding="utf-8")
        over_sections = []
        for title, body in split_sections(text):
            n = section_number(title)
            budget = SECTION_BUDGETS.get(n)
            if budget and len(body) > budget * 1.1:
                over_sections.append((title, len(body), budget))
        over_sections.sort(key=lambda x: x[1] - x[2], reverse=True)

        if not over_sections:
            print("  예산을 넘는 절이 없는데도 쪽수가 넘는다. 그림과 표가 지면을 먹는 것이다.",
                  file=sys.stderr)
            break

        print(f"  {round_no}차: 예산을 넘는 절 {len(over_sections)}개")
        for title, chars, budget in over_sections:
            prompt = TRIM_ONE_SECTION.format(
                title=title, chars=chars, target=budget, over=chars - budget
            )
            cmd = ([exe, "run", "-m", f"upstage/{args.model}", prompt]
                   if args.harness == "opencode"
                   else [exe, "--print", "--approve", "--model", f"upstage/{args.model}", "--", prompt])
            proc = subprocess.run(
                windows_cmd_wrapper(cmd), cwd=str(REPO_ROOT), env=env,
                capture_output=True, text=True, timeout=args.timeout,
                encoding="utf-8", errors="replace",
            )
            after = source.read_text(encoding="utf-8")
            new_len = next((len(b) for t, b in split_sections(after) if t == title), None)
            attempts.append({
                "round": round_no, "section": title, "budget": budget,
                "chars_before": chars, "chars_after": new_len,
                "exit_code": proc.returncode,
            })
            print(f"      {title[:34]:<36} {chars} → {new_len}자 (예산 {budget})")

        state = measure(args.limit)
        print(f"    → {state['pages']}쪽")

    within = state["pages"] <= args.limit
    result = {
        "limit": args.limit,
        "final_pages": state["pages"],
        "within_limit": within,
        "section_budgets": SECTION_BUDGETS,
        "attempts": attempts,
        "method": (
            "절 하나씩 줄인다. 보고서 전체를 한 번에 줄이라고 시키면 모델이 줄이는 대신 "
            "다시 쓰고, 그러면 길이가 그대로이거나 늘어난다."
        ),
        "note": "줄이면 안 되는 것(그림, 근거 파일 경로, 실패 기록)은 SKILL.md 가 정한다.",
    }
    path = write_json(REPO_ROOT / "report" / "trim_result.json", result)
    append_manifest("docx_conversion", run_record(
        "s12_trim", status="ok" if within else "failed",
        final_pages=state["pages"], limit=args.limit,
        n_section_edits=len(attempts), outputs=[rel(path)],
    ))

    print(f"\n최종 {state['pages']}쪽 / 제한 {args.limit}쪽 — {'제한 안' if within else '제한 초과'}")
    return 0 if within else 1


if __name__ == "__main__":
    raise SystemExit(main())
