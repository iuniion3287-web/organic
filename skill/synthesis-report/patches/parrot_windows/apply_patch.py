"""Parrot 을 윈도우에서 돌리기 위한 이식성 수정.

무엇이 문제인가
  inference.py 는 반응 SMILES 를 정규화할 때 pandarallel 의 parallel_apply 에
  람다를 넘긴다.

      test_df['text'] = test_df.text.parallel_apply(
          lambda x: caonicalize_rxn_smiles(x))

  리눅스는 fork 로 자식 프로세스를 만들기 때문에 부모가 import 해 둔 이름을
  그대로 물려받는다. 윈도우는 fork 가 없어 spawn 으로 새로 시작하고, 자식은
  모듈을 다시 읽는다. 그 과정에서 람다가 가리키는 전역 이름을 찾지 못해 멈춘다.

      NameError: name 'caonicalize_rxn_smiles' is not defined

  저장소가 제공하는 환경 파일 envs_cpu.yaml 은 리눅스 전용(linux-64 빌드 고정)이라
  이 경로가 드러나지 않았다.

무엇을 고치는가
  parallel_apply 를 apply 로 바꾼다. 하는 일은 같고, 여러 프로세스로 나누지 않을 뿐이다.
  이 과제는 반응 몇 건만 넣으므로 병렬로 얻을 이득이 없다.
  모델 가중치도, 예측 논리도, 빔서치 설정도 건드리지 않는다. 바뀌는 것은
  입력 SMILES 를 정규화하는 방식뿐이고 결과는 같다.

사용:
  python apply_patch.py --parrot-root <Parrot 저장소 경로>
  python apply_patch.py --parrot-root <경로> --revert
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

BACKUP_DIR = ".parrot_windows_backup"

OLD = """    test_df['text'] = test_df.text.parallel_apply(
        lambda x: caonicalize_rxn_smiles(x))"""

NEW = """    # 윈도우에는 fork 가 없어 pandarallel 의 자식 프로세스가 이 이름을 찾지 못한다.
    # 입력이 몇 건뿐이라 병렬로 얻을 이득도 없으므로 그냥 순차로 돌린다.
    test_df['text'] = test_df.text.apply(
        lambda x: caonicalize_rxn_smiles(x))"""

EDITS = [("inference.py", [(OLD, NEW)])]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parrot-root", required=True, type=Path)
    ap.add_argument("--revert", action="store_true")
    args = ap.parse_args()

    root: Path = args.parrot_root
    if not root.is_dir():
        print(f"중단: Parrot 저장소가 없다: {root}", file=sys.stderr)
        return 1
    backup = root / BACKUP_DIR

    if args.revert:
        if not backup.is_dir():
            print(f"중단: 되돌릴 백업이 없다: {backup}", file=sys.stderr)
            return 1
        for rel_path, _ in EDITS:
            src = backup / Path(rel_path).name
            if src.is_file():
                shutil.copy2(src, root / rel_path)
                print(f"  {rel_path}: 되돌렸다")
        print("되돌리기 완료.")
        return 0

    backup.mkdir(exist_ok=True)
    for rel_path, edits in EDITS:
        target = root / rel_path
        if not target.is_file():
            print(f"중단: 고칠 파일이 없다: {target}", file=sys.stderr)
            return 1
        text = target.read_text(encoding="utf-8")
        bak = backup / Path(rel_path).name
        if not bak.exists():
            shutil.copy2(target, bak)
        for old, new in edits:
            if new in text:
                print(f"  {rel_path}: 이미 적용돼 있다")
                continue
            if text.count(old) != 1:
                print(f"중단: {rel_path} 에서 고칠 자리를 정확히 찾지 못했다 "
                      f"({text.count(old)}곳). 저장소 판이 다를 수 있다.", file=sys.stderr)
                return 1
            text = text.replace(old, new)
            print(f"  {rel_path}: 고쳤다")
        target.write_text(text, encoding="utf-8")

    print(f"\n패치 완료. 원본은 {backup} 에 있다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
