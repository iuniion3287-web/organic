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
    upstage_api_key,
    run_record,
    write_json,
)
from s8_harness import resolve_harness_exe, windows_cmd_wrapper  # noqa: E402
from s10_docx import (  # noqa: E402
    BLOCKING_SECTIONS,
    SECTION_MAX,
    SECTION_MIN,
    TOTAL_MAX,
)

# SKILL.md 의 절별 예산과 같은 값이다. 한쪽을 고치면 다른 쪽도 고친다.
# 줄일 목표는 검사기가 정한 상한 그대로다. 제 표를 따로 두지 않는다.
#
# 따로 두었더니 두 표가 어긋났다. 이 표는 5절을 4,200자까지 봐주는데 s10_docx.py 는
# 2,800자에서 멈추었고, 9절은 이 표에 아예 없어서 3,083자가 되어도 줄일 대상이 되지
# 않았다. 그래서 줄이기를 돌려도 검사를 통과할 수 없는 자리가 생겼다. 한 회차가
# 거기서 맴돌았다.
SECTION_BUDGETS = dict(SECTION_MAX)

TRIM_ONE_SECTION = (
    "report/_trim_in.md 를 읽어라. 보고서의 한 절만 떼어 둔 파일이다.\n"
    "지금 {chars}자인데 {target}자까지 줄여야 한다. {over}자를 덜어내는 것이다.\n"
    "\n"
    "줄인 결과를 report/_trim_out.md 에 써라. **그 파일에만 쓴다.**\n"
    "report/report.md 는 열지도 말고 고치지도 마라. 다른 파일도 건드리지 마라.\n"
    "\n"
    "지켜야 할 것:\n"
    "- 절 제목(## 로 시작하는 줄)은 첫 줄에 그대로 둔다.\n"
    "- 그림 줄(![...](...))은 하나도 지우지 않는다. 글자 수에서 빼야 할 대상이 아니다.\n"
    "- 근거 파일 경로와 실패 기록은 남긴다.\n"
    "- 같은 말을 되풀이한 자리, 수치를 글줄로 길게 늘어놓은 자리, 본문에 길게 적은 "
    "SMILES 와 구조식부터 덜어낸다.\n"
    "- 새로 조사하지 마라. 주어진 글만 줄인다.\n"
    "\n"
    "**{target}자는 목표가 아니라 상한이다.** 두세 글자 덜어내고 끝내지 마라. "
    "문장을 통째로 들어내야 이만큼 줄어든다. 줄이고 나서 글자 수를 세어 확인해라.\n"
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


def clean_own_sessions(exe: str, env: dict) -> int:
    """이 저장소에서 만든 opencode 세션만 지운다.

    opencode 는 부를 때마다 세션을 쌓고, 세션 데이터베이스가 커지면 시작할 때
    정리하다 멈춘다. 재단은 절마다 한 번씩 부르므로 몇 번 만에 그 상태가 된다.
    지우는 것은 directory 가 이 저장소인 세션뿐이다. 다른 폴더에서 한 작업은 건드리지 않는다.
    """
    try:
        listing = subprocess.run(
            windows_cmd_wrapper([
                exe, "db",
                f"SELECT id FROM session WHERE directory='{REPO_ROOT.as_posix()}'",
                "--format", "tsv",
            ]),
            cwd=str(REPO_ROOT), env=env, capture_output=True, text=True,
            timeout=120, encoding="utf-8", errors="replace",
        )
    except Exception:
        return 0

    ids = [ln.strip() for ln in (listing.stdout or "").splitlines() if ln.strip().startswith("ses_")]
    for sid in ids:
        try:
            subprocess.run(windows_cmd_wrapper([exe, "session", "delete", sid]),
                           cwd=str(REPO_ROOT), env=env, capture_output=True,
                           text=True, timeout=120)
        except Exception:
            pass
    return len(ids)


def check_and_splice(source: Path, sections: list, idx: int, title: str,
                     out_file: Path, original: str) -> dict:
    """줄인 절을 검사한 뒤 본문에 끼워 넣는다.

    모델이 내놓은 글을 그대로 믿지 않는다. 제목이 바뀌었거나 그림이 사라졌거나
    오히려 길어졌으면 쓰지 않고 원래 글을 둔다. 파일 조립은 파이썬이 한다.
    모델에게 본문 전체를 맡기면 절 하나만 남기고 나머지를 지우는 일이 실제로 일어났다.
    """
    if not out_file.exists():
        return {"reason": "결과 파일이 없다. 그대로 둔다", "chars_after": len(original) - len(title)}

    trimmed = out_file.read_text(encoding="utf-8").strip()
    if not trimmed.startswith(title.split("\n")[0][:12]):
        return {"reason": "절 제목이 바뀌었다. 그대로 둔다", "chars_after": len(original) - len(title)}
    if trimmed.count("![") < original.count("!["):
        return {"reason": "그림이 사라졌다. 그대로 둔다", "chars_after": len(original) - len(title)}
    if len(trimmed) >= len(original):
        return {"reason": "줄지 않았다. 그대로 둔다", "chars_after": len(original) - len(title)}

    # 너무 줄여 온 것도 쓰지 않는다. 절마다 최소 분량이 있고, 그 아래로 내려가면
    # s10_docx.py 가 이번에는 '모자란다' 며 멈춘다. 줄이기가 한쪽 벽을 피하려다
    # 반대쪽 벽에 부딪히는 셈이다. 실제로 2절을 6,113자에서 4,228자로 줄여 놓아
    # 최소 5,000자에 걸렸고, 그 절을 처음부터 다시 쓰게 됐다.
    floor = SECTION_MIN.get(section_number(title))
    if floor and len(trimmed) - len(title) < floor:
        return {"reason": f"{floor}자 아래로 줄였다. 그대로 둔다",
                "chars_after": len(original) - len(title)}

    body = trimmed[len(title):] if trimmed.startswith(title) else "\n" + trimmed.split("\n", 1)[1]
    sections[idx] = (title, body if body.endswith("\n") else body + "\n")
    rebuilt = "".join((ttl + "\n" if ttl else "") + bd for ttl, bd in sections)
    source.write_text(rebuilt, encoding="utf-8")
    return {"reason": "줄였다", "chars_after": len(body)}


def measure(limit: int) -> dict:
    """현재 보고서를 워드로 변환해 쪽수를 잰다. 못 재면 못 쟀다고 돌려준다.

    쪽수를 못 재는 것이 여기서는 흔한 일이고, 멈출 까닭이 아니다. s10_docx.py 는 검사에
    걸리면 워드를 내놓지 않고, 워드가 없으면 s11_pages.py 는 쪽수를 셀 수 없다. 그런데
    s10_docx.py 가 걸렸을 때 내놓는 말이 바로 '이 스크립트를 돌려라' 다. 쪽수를 요구하고
    멈추면, 줄이라고 보낸 스크립트가 줄이지 않고 되돌아가는 셈이다. 실제로 그랬다.

    쪽수가 없어도 줄일 거리는 안다. 절마다 글자 수와 상한이 있고 본문 합계 상한도 있다.
    쪽수는 다 줄인 뒤 s11_pages.py 가 재면 된다. 쪽수를 짐작해 적지는 않는다.
    """
    py = sys.executable
    here = Path(__file__).parent
    count_file = REPO_ROOT / "report" / "page_count.json"
    if count_file.exists():
        count_file.unlink()
    for script, extra in (("s10_docx.py", []), ("s11_pages.py", ["--limit", str(limit)])):
        subprocess.run([py, str(here / script), *extra], cwd=str(REPO_ROOT),
                       capture_output=True, text=True, timeout=1800)
    if not count_file.exists():
        return {"pages": None,
                "note": "쪽수를 재지 못했다. s10_docx.py 가 검사에 걸려 워드가 없다."}
    return read_json(count_file)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--max-rounds", type=int, default=2)
    ap.add_argument("--harness", default="opencode")
    ap.add_argument("--model", default="solar-pro4")
    # 900초는 빠듯했다. 한 절을 줄이는 데 그 시간을 다 쓰고도 결과를 늦게 내놓은
    # 자리가 있었다. 기다리는 쪽이 다시 부르는 것보다 싸다.
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--clean-sessions", action="store_true", default=True,
                    help="부를 때마다 이 저장소의 opencode 세션을 지운다. 세션이 쌓이면 opencode 가 멈춘다")
    ap.add_argument("--keep-sessions", dest="clean_sessions", action="store_false")
    args = ap.parse_args()

    source = REPO_ROOT / "report" / "report.md"
    if not source.is_file():
        print(f"중단: 보고서가 없다: {rel(source)}", file=sys.stderr)
        return 1

    try:
        cfg = load_config()
        key = upstage_api_key(cfg)
    except MissingResource as e:
        print(f"중단: {e}", file=sys.stderr)
        return 1

    exe = resolve_harness_exe(args.harness)
    if not exe:
        print(f"중단: {args.harness} 실행 파일을 찾지 못했다.", file=sys.stderr)
        return 1

    env = dict(os.environ)
    env["UPSTAGE_API_KEY"] = key
    env["PYTHONUTF8"] = "1"

    def over_budget() -> bool:
        """아직 줄일 일이 남았는가. s10_docx.py 가 멈추는 까닭을 셋 다 본다.

        셋이다. 쪽수가 제한을 넘거나, 본문 합계가 TOTAL_MAX 를 넘거나, 멈추게 하는 절이
        제 상한을 넘거나.

        하나라도 빠뜨리면 줄이기가 할 일이 없다고 여기고 끝나는데 검사는 여전히 멈춰 있다.
        처음에는 쪽수만 보다가 합계에 걸린 원고를 그냥 보냈고, 합계를 더한 뒤에는 합계가
        36,615자로 내려간 원고를 7절 55자와 9절 486자가 남은 채로 보냈다.
        """
        pages = state.get("pages")
        if pages is not None and pages > args.limit:
            return True
        text = source.read_text(encoding="utf-8")
        if len(text) > TOTAL_MAX:
            return True
        for title, body in split_sections(text):
            n = section_number(title)
            if n in BLOCKING_SECTIONS and len(body) > SECTION_MAX[n]:
                return True
        return False

    state = measure(args.limit)
    def pages_str(st: dict) -> str:
        p = st.get("pages")
        return f"{p}쪽" if p is not None else "쪽수 아직 못 잼"

    print(f"처음: {pages_str(state)} (제한 {args.limit}쪽), "
          f"본문 {len(source.read_text(encoding='utf-8'))}자 (상한 {TOTAL_MAX}자)")

    attempts: list[dict] = []
    for round_no in range(1, args.max_rounds + 1):
        if not over_budget():
            break

        text = source.read_text(encoding="utf-8")
        over_sections = []
        for title, body in split_sections(text):
            n = section_number(title)
            budget = SECTION_BUDGETS.get(n)
            if not budget:
                continue
            # 10%의 여유는 조금 넘친 절까지 다시 쓰게 해 애꿎게 흔들지 않으려는 것이다.
            # 그러나 멈추게 하는 절에는 여유가 없다. 한 자만 넘어도 검사가 멈추므로,
            # 봐주면 줄이기는 할 일이 없다고 끝나고 검사는 여전히 멈춰 있다.
            slack = 1.0 if n in BLOCKING_SECTIONS else 1.1
            if len(body) > budget * slack:
                over_sections.append((title, len(body), budget))
        over_sections.sort(key=lambda x: x[1] - x[2], reverse=True)

        if not over_sections:
            print("  예산을 넘는 절이 없는데도 쪽수가 넘는다. 그림과 표가 지면을 먹는 것이다.",
                  file=sys.stderr)
            break

        print(f"  {round_no}차: 예산을 넘는 절 {len(over_sections)}개")
        in_file = REPO_ROOT / "report" / "_trim_in.md"
        out_file = REPO_ROOT / "report" / "_trim_out.md"

        for title, chars, budget in over_sections:
            text_now = source.read_text(encoding="utf-8")
            sections = split_sections(text_now)
            idx = next((i for i, (ttl, _) in enumerate(sections) if ttl == title), None)
            if idx is None:
                continue
            original = title + sections[idx][1]

            in_file.write_text(original, encoding="utf-8")
            if out_file.exists():
                out_file.unlink()

            # 모델은 시킨 것보다 적게 줄인다. 3,705자를 3,703자로 줄여 놓고 '줄였다' 고 한다.
            # 그래서 목표를 더 깎아 부른다. 덜 줄여도 예산 근처에는 닿게 하려는 것이다.
            # 검사와 조립은 파이썬이 하므로, 너무 많이 줄여 오면 그때 걸러진다.
            # 겨누는 값은 최소 분량 위여야 한다. 그러지 않으면 모델은 시킨 대로
            # 줄이고, 그 결과가 바닥을 뚫어 검사가 다시 멈춘다.
            floor = SECTION_MIN.get(section_number(title), 0)
            ask = max(int(min(budget, chars * 0.75)), 400, floor)
            prompt = TRIM_ONE_SECTION.format(chars=chars, target=ask, over=chars - ask)
            if args.harness == "opencode" and args.clean_sessions:
                clean_own_sessions(exe, env)
            cmd = ([exe, "run", "-m", f"upstage/{args.model}", prompt]
                   if args.harness == "opencode"
                   else [exe, "--print", "--approve", "--model", f"upstage/{args.model}", "--", prompt])
            # 시간이 다 되어도 스크립트를 죽이지 않는다. 한 절이 늦은 것이 나머지 절을
            # 포기할 까닭은 아니고, 무엇보다 늦게라도 써 둔 결과가 있다. 실제로 5절에서
            # 시간이 끝났을 때 report/_trim_out.md 는 이미 쓰여 있었고, 예외가 그대로
            # 올라가 그 결과까지 함께 버려졌다.
            # 써 둔 것이 쓸 만한지는 아래 check_and_splice 가 가린다. 여기서 가리지 않는다.
            timed_out = False
            try:
                proc_code = subprocess.run(
                    windows_cmd_wrapper(cmd), cwd=str(REPO_ROOT), env=env,
                    capture_output=True, text=True, timeout=args.timeout,
                    encoding="utf-8", errors="replace",
                ).returncode
            except subprocess.TimeoutExpired:
                timed_out = True
                proc_code = None
                print(f"      {title[:30]:<32} {args.timeout}초가 다 됐다. "
                      f"써 둔 결과가 있는지 본다.")

            verdict = check_and_splice(source, sections, idx, title, out_file, original)
            attempts.append({
                "round": round_no, "section": title, "budget": budget,
                "chars_before": chars, "result": verdict["reason"],
                "chars_after": verdict["chars_after"], "exit_code": proc_code,
                "timed_out": timed_out,
            })
            print(f"      {title[:30]:<32} {chars} → {verdict['chars_after']}자 · {verdict['reason']}")

        for f in (in_file, out_file):
            if f.exists():
                f.unlink()

        state = measure(args.limit)
        print(f"    → {pages_str(state)}, "
              f"본문 {len(source.read_text(encoding='utf-8'))}자")

    chars_now = len(source.read_text(encoding="utf-8"))
    within = not over_budget()
    result = {
        "limit": args.limit,
        "final_pages": state["pages"],
        "total_max": TOTAL_MAX,
        "final_chars": chars_now,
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

    print(f"\n최종 {pages_str(state)} / 제한 {args.limit}쪽, "
          f"본문 {chars_now}자 / 상한 {TOTAL_MAX}자 — {'제한 안' if within else '제한 초과'}")
    if within and state.get("pages") is None:
        print("    분량은 상한 안에 들었다. 쪽수는 s10_docx.py 를 통과시킨 뒤"
              " s11_pages.py 가 잰다.")
    return 0 if within else 1


if __name__ == "__main__":
    raise SystemExit(main())
