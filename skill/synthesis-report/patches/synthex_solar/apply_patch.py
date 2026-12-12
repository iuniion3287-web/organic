"""SynthEx 를 Solar Pro 4 로 돌릴 수 있게 고치는 패치.

SynthEx submission 브랜치는 Gemini 전용이다. 이 과제는 SynthEx 내부 추론 LLM도
Solar Pro 4 여야 하므로 공급자를 하나 더 붙인다. 바꾸는 곳은 세 군데뿐이다.

  1. src/synthex/integrations/solar.py 를 새로 넣는다 (SolarClient).
  2. src/synthex/config.py 의 provider 를 Literal["gemini"] -> Literal["gemini", "solar"] 로 넓힌다.
  3. src/synthex/application.py 가 config.llm.provider 를 보고 클라이언트를 고르게 한다.

SynthEx 의 추론 논리(StrategyGenerator, RouteBuilder, Critic, Editor, Analyst)와
반응 검증·파일 저장은 하나도 건드리지 않는다.

되돌리기: --revert 를 주면 원본으로 되돌린다 (.synthex_solar_backup 에 보관한다).

사용:
  python apply_patch.py --synthex-root C:/path/to/synthex
  python apply_patch.py --synthex-root C:/path/to/synthex --revert
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BACKUP_DIR_NAME = ".synthex_solar_backup"

CONFIG_OLD = 'provider: Literal["gemini"] = "gemini"'
CONFIG_NEW = 'provider: Literal["gemini", "solar"] = "gemini"'

APP_OLD = """from synthex.integrations.gemini import GeminiClient"""
APP_NEW = """from synthex.integrations.gemini import GeminiClient
from synthex.integrations.solar import SolarClient"""

APP_CALL_OLD = """    llm = GeminiClient(
        model=config.llm.model,
        use_vertex_ai=config.llm.use_vertex_ai,
        timeout_seconds=config.llm.timeout_seconds,
        max_attempts=config.llm.max_attempts,
        thinking_level=config.llm.thinking_level,
    )"""

APP_CALL_NEW = """    if config.llm.provider == "solar":
        llm = SolarClient(
            model=config.llm.model,
            timeout_seconds=config.llm.timeout_seconds,
            max_attempts=config.llm.max_attempts,
            thinking_level=config.llm.thinking_level,
        )
    else:
        llm = GeminiClient(
            model=config.llm.model,
            use_vertex_ai=config.llm.use_vertex_ai,
            timeout_seconds=config.llm.timeout_seconds,
            max_attempts=config.llm.max_attempts,
            thinking_level=config.llm.thinking_level,
        )"""

sys.path.insert(0, str(HERE))
from windows_fix import WINDOWS_EDITS  # noqa: E402

EDITS = [
    ("src/synthex/config.py", [(CONFIG_OLD, CONFIG_NEW)]),
    ("src/synthex/application.py", [(APP_OLD, APP_NEW), (APP_CALL_OLD, APP_CALL_NEW)]),
] + WINDOWS_EDITS
NEW_FILES = [("solar.py", "src/synthex/integrations/solar.py")]


def backup_path(root: Path, rel: str) -> Path:
    return root / BACKUP_DIR_NAME / rel


def apply(root: Path) -> int:
    for rel, edits in EDITS:
        target = root / rel
        if not target.exists():
            print(f"중단: 고칠 파일이 없다: {target}", file=sys.stderr)
            return 1
        text = target.read_text(encoding="utf-8")
        for old, new in edits:
            if new in text:
                print(f"  {rel}: 이미 적용돼 있다")
                continue
            if text.count(old) != 1:
                print(
                    f"중단: {rel} 에서 바꿀 자리를 정확히 한 번 찾지 못했다 ({text.count(old)}번). "
                    "SynthEx 버전이 다를 수 있다. 직접 확인한다.",
                    file=sys.stderr,
                )
                return 1
            bak = backup_path(root, rel)
            if not bak.exists():
                bak.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, bak)
            text = text.replace(old, new)
            target.write_text(text, encoding="utf-8")
            print(f"  {rel}: 고쳤다")

    for src_name, rel in NEW_FILES:
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(HERE / src_name, target)
        print(f"  {rel}: 넣었다")

    print("\n패치 완료. 이제 설정 파일에서 이렇게 쓴다:")
    print("  llm:\n    provider: solar\n    model: solar-pro-4")
    print("환경변수 UPSTAGE_API_KEY 가 있어야 한다.")
    return 0


def revert(root: Path) -> int:
    bdir = root / BACKUP_DIR_NAME
    if not bdir.exists():
        print(f"중단: 되돌릴 백업이 없다: {bdir}", file=sys.stderr)
        return 1
    for rel, _ in EDITS:
        bak = backup_path(root, rel)
        if bak.exists():
            shutil.copy2(bak, root / rel)
            print(f"  {rel}: 되돌렸다")
    for _, rel in NEW_FILES:
        target = root / rel
        if target.exists():
            target.unlink()
            print(f"  {rel}: 지웠다")
    shutil.rmtree(bdir)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthex-root", required=True)
    ap.add_argument("--revert", action="store_true")
    args = ap.parse_args()

    root = Path(args.synthex_root).expanduser().resolve()
    if not (root / "src" / "synthex").exists():
        print(f"중단: SynthEx 저장소가 아니다: {root}", file=sys.stderr)
        return 1
    return revert(root) if args.revert else apply(root)


if __name__ == "__main__":
    raise SystemExit(main())
