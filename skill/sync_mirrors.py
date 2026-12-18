"""스킬 거울 사본을 본체와 맞춘다.

하네스마다 스킬을 찾는 자리가 다르다. opencode 는 `.opencode/skills/`, pi 와 feynman 은
`.agents/skills/`, 클로드 코드는 `.claude/skills/` 를 본다. 본체는 `skill/synthesis-report/`
하나이고 나머지는 사본이다.

사본을 손으로 복사하다 보면 어긋난다. 어긋나면 하네스마다 다른 지침으로 돌아가는데,
하네스 비교가 이 과제의 항목이므로 그것은 결과를 망친다. 그래서 복사를 사람이 하지 않는다.

    python skill/sync_mirrors.py          # 사본을 본체와 맞춘다
    python skill/sync_mirrors.py --check  # 맞는지 보기만 한다 (다르면 종료코드 1)
"""
from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE = REPO_ROOT / "skill" / "synthesis-report"
MIRRORS = (
    REPO_ROOT / ".opencode" / "skills" / "synthesis-report",
    REPO_ROOT / ".agents" / "skills" / "synthesis-report",
    REPO_ROOT / ".claude" / "skills" / "synthesis-report",
)
# 사본에 넣는 것만 적는다. figures, patches, references 는 본체에서 상대경로로 읽으므로
# 사본에 둘 필요가 없다. 두면 같은 그림이 네 벌이 된다.
COPIED = ("SKILL.md", "scripts")


def targets() -> list[tuple[Path, Path]]:
    pairs: list[tuple[Path, Path]] = []
    for name in COPIED:
        src = SOURCE / name
        if src.is_file():
            pairs += [(src, m / name) for m in MIRRORS]
        elif src.is_dir():
            for f in sorted(src.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    rel = f.relative_to(SOURCE)
                    pairs += [(f, m / rel) for m in MIRRORS]
    return pairs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="맞는지 보기만 한다")
    args = ap.parse_args()

    if not SOURCE.is_dir():
        print(f"중단: 본체가 없다: {SOURCE}", file=sys.stderr)
        return 1

    differing: list[Path] = []
    copied = 0
    for src, dst in targets():
        same = dst.is_file() and filecmp.cmp(src, dst, shallow=False)
        if same:
            continue
        if args.check:
            differing.append(dst.relative_to(REPO_ROOT))
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied += 1

    if args.check:
        if differing:
            print(f"중단: 본체와 다른 사본이 {len(differing)}개다.", file=sys.stderr)
            for p in differing:
                print(f"    {p.as_posix()}", file=sys.stderr)
            print("  python skill/sync_mirrors.py 로 맞춘다.", file=sys.stderr)
            return 1
        print(f"사본 {len(MIRRORS)}자리가 본체와 같다.")
        return 0

    print(f"사본을 맞췄다. 고친 파일 {copied}개, 자리 {len(MIRRORS)}곳.")
    for m in MIRRORS:
        print(f"    {m.relative_to(REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
