"""13단계 · 절 하나만 다시 쓴다

지침을 고쳤는데 보고서 한 절만 바뀌면 되는 경우가 있다. 전체를 다시 생성하면
멀쩡한 절까지 흔들리고 시간도 오래 걸린다. 그럴 때 이 단계로 그 절만 다시 쓴다.

보고서 본문을 사람이 고치는 것이 아니다. 고친 지침을 하네스가 읽고 다시 쓴다.
조립은 파이썬이 한다. 모델에게 본문 전체를 맡기면 다른 절을 지우는 일이 생긴다.

사용: python s13_section.py "## 1. 표적 물질 선정" [--harness opencode]
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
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
from s8_harness import resolve_harness_exe, windows_cmd_wrapper  # noqa: E402
from s12_trim import clean_own_sessions, split_sections  # noqa: E402

PROMPT = (
    "synthesis-report 스킬을 읽어라. 그 지침이 '{title}' 절을 어떻게 쓰라고 하는지 확인한다.\n"
    "\n"
    "지금 그 절은 report/_section_in.md 에 떼어 두었다. 읽어라.\n"
    "지침이 바뀌었으므로 그 절을 **지침대로 다시 써라.**\n"
    "\n"
    "다시 쓴 결과를 report/_section_out.md 에 써라. **그 파일에만 쓴다.**\n"
    "report/report.md 는 열지도 말고 고치지도 마라.\n"
    "\n"
    "지켜야 할 것:\n"
    "- 절 제목('{title}')은 첫 줄에 그대로 둔다.\n"
    "- 그림 줄(![...](...))은 하나도 빠뜨리지 않는다. 원래 있던 그림을 모두 넣는다.\n"
    "- 분량은 원래와 비슷하게 맞춘다. 지금 {chars}자이므로 {low}~{high}자 사이로 쓴다.\n"
    "- 근거가 필요한 수치는 experiment/ 아래 파일에서 확인한다. 지어내지 않는다.\n"
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("title", help="다시 쓸 절의 제목. 예: '## 1. 표적 물질 선정'")
    ap.add_argument("--harness", default="opencode")
    ap.add_argument("--model", default="solar-pro4")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--tolerance", type=float, default=0.35,
                    help="원래 분량에서 얼마나 벗어나도 받아들일지")
    args = ap.parse_args()

    source = REPO_ROOT / "report" / "report.md"
    if not source.is_file():
        print(f"중단: 보고서가 없다: {rel(source)}", file=sys.stderr)
        return 1

    sections = split_sections(source.read_text(encoding="utf-8"))
    idx = next((i for i, (ttl, _) in enumerate(sections) if ttl.strip() == args.title.strip()), None)
    if idx is None:
        print(f"중단: '{args.title}' 절을 찾지 못했다. 있는 절:", file=sys.stderr)
        for ttl, _ in sections:
            if ttl:
                print(f"  {ttl}", file=sys.stderr)
        return 1

    title, body = sections[idx]
    original = title + body
    chars = len(original)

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

    in_file = REPO_ROOT / "report" / "_section_in.md"
    out_file = REPO_ROOT / "report" / "_section_out.md"
    backup = REPO_ROOT / "report" / "report.md.bak"
    shutil.copy2(source, backup)

    in_file.write_text(original, encoding="utf-8")
    if out_file.exists():
        out_file.unlink()

    low, high = int(chars * (1 - args.tolerance)), int(chars * (1 + args.tolerance))
    prompt = PROMPT.format(title=title.strip(), chars=chars, low=low, high=high)

    if args.harness == "opencode":
        clean_own_sessions(exe, env)
        cmd = [exe, "run", "-m", f"upstage/{args.model}", prompt]
    else:
        cmd = [exe, "--print", "--approve", "--model", f"upstage/{args.model}", "--", prompt]

    print(f"'{title.strip()}' 절을 다시 쓰게 한다 (지금 {chars}자, 목표 {low}~{high}자)...")
    proc = subprocess.run(
        windows_cmd_wrapper(cmd), cwd=str(REPO_ROOT), env=env,
        capture_output=True, text=True, timeout=args.timeout,
        encoding="utf-8", errors="replace",
    )

    reason = None
    if not out_file.exists():
        reason = "결과 파일이 없다"
    else:
        new_text = out_file.read_text(encoding="utf-8").strip()
        if not new_text.startswith(title.strip()[:12]):
            reason = "절 제목이 바뀌었다"
        elif new_text.count("![") < original.count("!["):
            reason = (f"그림이 줄었다 ({original.count('![')} -> {new_text.count('![')})")
        elif not (low * 0.8 <= len(new_text) <= high * 1.2):
            reason = f"분량이 너무 벗어났다 ({len(new_text)}자)"

    if reason:
        print(f"받아들이지 않았다: {reason}. 원래 글을 그대로 둔다.", file=sys.stderr)
        result = {"title": title.strip(), "applied": False, "reason": reason,
                  "chars_before": chars, "exit_code": proc.returncode}
    else:
        new_body = new_text[len(title.strip()):]
        sections[idx] = (title, (new_body if new_body.endswith("\n") else new_body + "\n"))
        rebuilt = "".join((ttl + "\n" if ttl else "") + bd for ttl, bd in sections)
        source.write_text(rebuilt, encoding="utf-8")
        print(f"다시 썼다: {chars} -> {len(new_text)}자")
        result = {"title": title.strip(), "applied": True, "reason": "받아들였다",
                  "chars_before": chars, "chars_after": len(new_text),
                  "exit_code": proc.returncode}

    for f in (in_file, out_file):
        if f.exists():
            f.unlink()

    result["backup"] = rel(backup)
    result["note"] = (
        "보고서 본문을 사람이 고친 것이 아니다. 고친 지침을 하네스가 읽고 그 절만 다시 썼다. "
        "제목이 바뀌거나 그림이 줄거나 분량이 크게 벗어나면 받아들이지 않고 원래 글을 둔다."
    )
    path = write_json(REPO_ROOT / "report" / "section_rewrite.json", result)
    append_manifest("report_edit", run_record(
        "s13_section", status="ok" if result["applied"] else "skipped",
        section=title.strip(), outputs=[rel(path)],
    ))
    return 0 if result["applied"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
