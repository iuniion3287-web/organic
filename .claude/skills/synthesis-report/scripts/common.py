"""공통 경로 해석과 기록 보조.

이 파일은 값을 만들어 내지 않는다. 경로를 찾고, 없으면 없다고 말한다.
설정은 저장소 루트의 config.json 에서 읽고, 환경변수로 덮어쓸 수 있다.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

def _utf8_stdio() -> None:
    """이 스킬의 출력은 코드페이지와 상관없이 UTF-8 로 내보낸다.

    검사기가 무엇이 틀렸는지 한글로 일러 주어도, 윈도 콘솔 기본 코드페이지(CP949)로
    나가면 그 바이트를 UTF-8 로 읽는 하네스 눈에는 깨진 글자만 닿는다. 그러면 하네스는
    멈춘 까닭을 읽지 못하고 지어낸다. 실제로 한 회차가 원고에 한 번도 없는 낱말을
    '504회 쓰였다' 고 믿고 한 시간 넘게 그것을 지우려 들었다. 504 는 낱말이 들어 있던
    줄 번호였다.

    고칠 곳은 콘솔이 아니라 여기다. 보이는 글자가 깨지는 것은 화면의 일이고 파일과
    파이프는 멀쩡해야 한다. 원고를 다른 인코딩으로 다시 저장하는 것은 여전히 금지다.
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="backslashreplace")
        except (ValueError, OSError):
            pass


_utf8_stdio()


def _find_repo_root() -> Path:
    """제 파일 위치에서 위로 올라가며 `config.json` 이 있는 자리를 저장소 루트로 삼는다.

    자리 이름을 세어 찾으면 안 된다. 이 스킬은 `skill/synthesis-report/scripts/` 말고
    `.opencode/skills/synthesis-report/scripts/` 와 `.agents/…` 에도 같은 사본으로 들어 있고,
    깊이가 같아서 네 단계만 올라가면 `.opencode` 를 루트로 잡는다. 그러면 `config.json` 을
    못 찾고 `experiment/` 도 `.opencode/experiment/` 에 새로 쓰인다. 실제로 그렇게 쓰인 일이 있다.
    """
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "config.json").is_file() and (parent / "experiment").is_dir():
            return parent
    return here.parents[3]


REPO_ROOT = _find_repo_root()
SKILL_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "config.json"


class MissingResource(RuntimeError):
    """실행에 필요한 파일·프로그램이 없을 때. 대체값을 만들지 않고 중단한다."""


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        raise MissingResource(
            f"config.json 이 없다: {CONFIG_PATH}\n"
            "README.md 의 '1. 설정' 을 따라 config.json 을 만든 뒤 다시 실행한다."
        )
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def resolve(cfg: dict, key: str, *, required: bool = True) -> Path | None:
    """config.json 의 경로 항목을 Path 로 바꾼다. 환경변수 ORGANIC_<KEY> 가 우선한다."""
    raw = os.environ.get(f"ORGANIC_{key.upper()}") or cfg.get("paths", {}).get(key)
    if not raw:
        if required:
            raise MissingResource(
                f"config.json 의 paths.{key} 가 비어 있다. 환경변수 ORGANIC_{key.upper()} 로도 지정할 수 있다."
            )
        return None
    p = Path(raw).expanduser()
    if not p.exists():
        if required:
            raise MissingResource(f"paths.{key} 가 가리키는 경로가 없다: {p}")
        return None
    return p


def load_targets() -> dict[str, dict]:
    path = SKILL_ROOT / "references" / "targets.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {t["key"]: t for t in data["targets"]}


def target_dir(key: str) -> Path:
    d = REPO_ROOT / "experiment" / key
    d.mkdir(parents=True, exist_ok=True)
    return d


def write_json(path: Path, obj) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


OPENCODE_AUTH = Path.home() / ".local" / "share" / "opencode" / "auth.json"


def upstage_api_key(cfg: dict) -> str:
    """Solar 를 부르는 데 쓸 열쇠. 두 자리를 차례로 본다.

    열쇠를 가진 자리는 둘이다. `config.json` 의 `upstage_env_file` 이 가리키는 `.env` 와,
    opencode 가 로그인할 때 적어 둔 `~/.local/share/opencode/auth.json` 이다. 둘 다 사용자가
    제 손으로 만든 것이고, 어느 쪽을 읽든 같은 열쇠다.

    한 자리만 보면 안 된다. `.env` 가 있던 폴더는 지워질 수 있고 실제로 지워졌다. 그때
    s12_trim.py 가 분량을 줄이지 못하고 멈췄는데, opencode 는 바로 그 순간에도 같은 열쇠로
    로그인해 돌고 있었다. 있는 열쇠를 못 찾아 멈추는 것은 '없으면 알린다' 가 아니라 버그다.

    어느 자리에도 없으면 열쇠를 지어내지 말고 MissingResource 로 멈춘다.
    """
    looked: list[str] = []

    env_file = resolve(cfg, "upstage_env_file", required=False)
    if env_file and env_file.is_file():
        for line in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip().startswith("UPSTAGE_API_KEY"):
                key = line.partition("=")[2].strip().strip('"').strip("'")
                if key:
                    return key
        looked.append(f"{env_file} (UPSTAGE_API_KEY 줄이 없다)")
    else:
        looked.append(f"{env_file or cfg.get('paths', {}).get('upstage_env_file')} (파일이 없다)")

    if OPENCODE_AUTH.is_file():
        try:
            auth = json.loads(OPENCODE_AUTH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            looked.append(f"{OPENCODE_AUTH} (JSON 이 깨졌다)")
        else:
            key = (auth.get("upstage") or {}).get("key")
            if key:
                return key
            looked.append(f"{OPENCODE_AUTH} (upstage 항목이 없다)")
    else:
        looked.append(f"{OPENCODE_AUTH} (파일이 없다)")

    raise MissingResource(
        "Solar 를 부를 열쇠를 찾지 못했다. 본 자리:\n  "
        + "\n  ".join(looked)
        + "\n둘 중 하나를 갖춘다. opencode 라면 `opencode auth login` 으로 upstage 에 로그인하면 된다."
    )


def rel(path: Path) -> str:
    """보고서가 가리킬 저장소 기준 상대경로."""
    try:
        return Path(path).resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return Path(path).as_posix()


def package_version(name: str) -> str | None:
    try:
        from importlib.metadata import version

        return version(name)
    except Exception:
        return None


def run_record(step: str, *, status: str, **extra) -> dict:
    """단계별 실행 기록 한 줄.

    status
      ok       끝까지 돌아 쓸 수 있는 결과가 나왔다
      partial  중간 단계까지는 나왔지만 끝내지 못했다. 그 중간 산출물도 결과로 쓴다
      failed   쓸 수 있는 것이 나오지 않았다
      skipped  일부러 건너뛰었다
    """
    assert status in {"ok", "partial", "failed", "skipped"}
    rec = {"step": step, "status": status, "at": now_iso()}
    rec.update(extra)
    return rec


def append_manifest(key: str, record: dict) -> Path:
    """experiment/<key>/manifest.json 에 실행 기록을 누적한다. 원본 출력은 지우지 않는다."""
    path = target_dir(key) / "manifest.json"
    if path.exists():
        man = read_json(path)
    else:
        man = {
            "target": key,
            "created": now_iso(),
            "environment": environment_record(),
            "steps": [],
        }
    man["updated"] = now_iso()
    man["steps"] = [s for s in man["steps"] if s.get("step") != record.get("step")]
    man["steps"].append(record)
    write_json(path, man)
    return path


def environment_record() -> dict:
    return {
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "platform": platform.platform(),
        "packages": {
            n: package_version(n)
            for n in ("rdkit", "aizynthfinder", "torch", "transformers", "xgboost", "drfp", "python-docx")
        },
    }


def external_version(cmd: list[str]) -> str | None:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr) else None
    except Exception:
        return None
