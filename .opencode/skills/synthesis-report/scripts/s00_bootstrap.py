"""0단계 · 저장소를 받고, 보고서 쓰는 일은 새 회차에 맡긴다

왜 새 회차에 맡기는가
  주소만 받아 빈 자리에서 시작하면, 한 회차 안에 클론하고 설정을 보고 아홉 절을 쓰고
  워드로 내보내고 쪽수를 세고 넘치면 줄이는 일을 다 해야 한다. 그 분량이 한 회차에
  쓸 수 있는 양을 넘긴다. 빈 폴더에서 주소만 주고 돌린 회차를 여섯 번 재어 보니
  매번 다른 자리에서 중간에 끝났다. 걸린 자리는 그때마다 막았지만, 할 일이 많다는
  것 자체는 남는다.

  저장소 안에서 시작한 회차는 한 번에 끝났다. 그러니 바깥 회차는 저장소를 받는 일만
  하고, 보고서 쓰는 일은 저장소 안에서 도는 새 회차에 넘긴다. 새 회차는 처음부터
  저장소 안에 있으므로 쓸 수 있는 분량을 모두 글 쓰는 데 쓴다.

  s12_trim.py 가 절을 줄일 때 쓰는 방식과 같다. 거기서도 파이썬이 하네스를 부른다.

사용: python s00_bootstrap.py [--harness opencode] [--model solar-pro4]
      python s00_bootstrap.py --clone-only     (받기만 하고 부르지 않는다)
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_URL = "https://github.com/iuniion3287-web/organic"
REPO_DIR = "organic"
MARKERS = ("config.json", "experiment", "skill")

# 안쪽 회차가 이 스크립트를 또 부르면 끝없이 돈다. 안쪽에는 이 표시를 넘겨 두고,
# 표시가 있으면 부르지 않는다.
GUARD = "ORGANIC_BOOTSTRAPPED"

WRITE_PROMPT = (
    "synthesis-report 스킬의 지침(skill/synthesis-report/SKILL.md)을 읽고, "
    "그 지침대로 보고서를 끝까지 만들어라. "
    "너는 이미 저장소 안에 있다. 다시 클론하지 마라. "
    "experiment/ 아래에 여섯 모델의 실행 결과가 이미 들어 있으니 모델을 다시 돌리지 마라. "
    "report/report.md 를 쓰고, s10_docx.py 와 s11_pages.py 를 돌려 "
    "report/report.pdf 까지 만들어야 끝난 것이다."
)


def repo_here(where: Path) -> bool:
    """이 자리가 저장소 루트인지 본다."""
    return all((where / m).exists() for m in MARKERS)


def find_repo(start: Path) -> Path | None:
    """지금 자리와 그 위, 그리고 바로 아래 organic/ 에서 저장소를 찾는다."""
    if repo_here(start):
        return start
    for parent in start.parents:
        if repo_here(parent):
            return parent
    cand = start / REPO_DIR
    if repo_here(cand):
        return cand
    return None


def clone(into: Path) -> Path | None:
    """저장소를 받는다. 성공했는지는 글이 아니라 파일로 가린다.

    git clone 은 'Cloning into ...' 를 stderr 로 쓴다. 파워셸은 그것을 오류처럼
    감싸 보여 주므로, 글만 보면 잘 받고도 실패로 읽는다. 실제로 그렇게 멈춘 적이 있다.
    """
    target = into / REPO_DIR
    if repo_here(target):
        print(f"이미 받아 둔 저장소가 있다: {target}")
        return target
    if not shutil.which("git"):
        print("중단: git 이 없다. git 을 깔아야 저장소를 받을 수 있다.", file=sys.stderr)
        return None

    print(f"저장소를 받는다: {REPO_URL}")
    subprocess.run(["git", "clone", "--quiet", REPO_URL, str(target)],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
    if repo_here(target):
        print(f"받았다: {target}")
        return target

    missing = [m for m in MARKERS if not (target / m).exists()]
    print(f"중단: 저장소를 받지 못했다. 빠진 것: {missing}\n"
          "  망이 막혀 있거나 주소가 틀렸다. 보고서를 지어내지 말고 여기서 멈춘다.",
          file=sys.stderr)
    return None


def harness_exe(name: str) -> str | None:
    """하네스 실행 파일을 찾는다. s8_harness.py 의 것을 쓰고, 없으면 which 로 찾는다."""
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    try:
        from s8_harness import resolve_harness_exe
        return resolve_harness_exe(name)
    except Exception:
        if os.name == "nt":
            return (shutil.which(name + ".cmd") or shutil.which(name + ".exe")
                    or shutil.which(name))
        return shutil.which(name)


def wrap(cmd: list[str]) -> list[str]:
    """윈도우에서 .cmd 는 셸을 거쳐야 돈다."""
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here))
    try:
        from s8_harness import windows_cmd_wrapper
        return windows_cmd_wrapper(cmd)
    except Exception:
        return cmd


def pdf_pages(pdf: Path) -> int:
    data = pdf.read_bytes()
    return len(re.findall(rb"/Type\s*/Page[^s]", data))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--harness", default="opencode")
    ap.add_argument("--model", default="solar-pro4")
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--clone-only", action="store_true",
                    help="저장소만 받고 하네스를 부르지 않는다")
    args = ap.parse_args()

    cwd = Path.cwd().resolve()
    repo = find_repo(cwd)
    if repo is None:
        repo = clone(cwd)
        if repo is None:
            return 1

    if args.clone_only:
        print(f"저장소가 준비됐다: {repo}\n"
              f"  이제 그 안에서 보고서를 쓴다. 먼저 'cd {repo.name}' 한다.")
        return 0

    if os.environ.get(GUARD):
        print(f"저장소가 준비됐다: {repo}\n"
              "  이 회차는 이미 안쪽 회차다. 하네스를 또 부르지 않는다.\n"
              "  여기서부터는 지침의 '5. 보고서' 를 따라 직접 쓴다.")
        return 0

    exe = harness_exe(args.harness)
    if not exe:
        print(f"저장소는 받았다: {repo}\n"
              f"  다만 {args.harness} 실행 파일을 찾지 못해 새 회차를 부를 수 없다.\n"
              f"  'cd {repo.name}' 한 뒤 지침의 '5. 보고서' 를 따라 직접 쓴다.",
              file=sys.stderr)
        return 0

    env = dict(os.environ)
    env[GUARD] = "1"
    env["PYTHONUTF8"] = "1"

    cmd = ([exe, "run", "-m", f"upstage/{args.model}", WRITE_PROMPT]
           if args.harness == "opencode"
           else [exe, "--print", "--approve", "--model", f"upstage/{args.model}",
                 "--", WRITE_PROMPT])

    print(f"\n보고서 쓰는 일을 새 회차에 맡긴다 ({args.harness} · {args.model}).")
    print(f"  일하는 자리: {repo}")
    print("  이 회차는 클론만 했으므로, 새 회차는 쓸 수 있는 분량을 모두 글에 쓴다.")
    print("  오래 걸린다. 끝날 때까지 기다린다.\n")

    try:
        proc = subprocess.run(wrap(cmd), cwd=str(repo), env=env,
                              timeout=args.timeout)
    except subprocess.TimeoutExpired:
        print(f"\n중단: 새 회차가 {args.timeout}초 안에 끝나지 않았다.", file=sys.stderr)
        return 1

    pdf = repo / "report" / "report.pdf"
    if not pdf.is_file():
        print("\n중단: 새 회차가 report/report.pdf 를 만들지 못했다.\n"
              f"  남은 것을 보려면 'cd {repo.name}' 한 뒤 report/ 를 본다.\n"
              "  원고(report/report.md)가 있으면 s10_docx.py 와 s11_pages.py 를 이어서 돌린다.",
              file=sys.stderr)
        return 1

    pages = pdf_pages(pdf)
    print(f"\n보고서가 나왔다: {pdf}")
    print(f"  {pages}쪽 · {pdf.stat().st_size:,} bytes")
    if pages > 20:
        print(f"  다만 {pages}쪽이라 20쪽 제한을 넘는다. "
              "s12_trim.py 로 줄이고 s10_docx.py, s11_pages.py 를 다시 돌린다.",
              file=sys.stderr)
        return 1
    print(f"  새 회차의 끝난 코드: {proc.returncode}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
