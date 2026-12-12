"""SynthEx 를 윈도우에서 돌리기 위한 이식성 수정.

무엇이 문제인가
  SynthEx 는 체크포인트를 쓸 때 본문의 SHA-256 을 먼저 계산하고(개행이 "\\n" 인 상태),
  그 뒤 Path.write_text(text) 로 저장한다. 윈도우에서 write_text 는 텍스트 모드라
  "\\n" 을 "\\r\\n" 으로 바꿔 쓴다. 그래서 파일을 다시 읽어 해시를 내면 기록해 둔 값과 달라지고,
  SynthEx 가 자기가 방금 쓴 파일을 '변조됨'으로 판정하며 멈춘다.

      ValueError: checkpoint digest mismatch: strategies.json

  저장소 README 가 밝힌 시험 환경은 macOS 와 Ubuntu 뿐이라 이 경로가 드러나지 않았다.

무엇을 고치는가
  파일을 쓸 때 개행을 바꾸지 않도록 newline="\\n" 을 준다.
  같이, 인코딩을 UTF-8 로 못박는다. 지정하지 않으면 윈도우 한국어 환경에서 cp949 로 읽고 써서
  한글이나 특수문자가 든 내용이 깨진다.

  SynthEx 의 계산 논리는 건드리지 않는다. 바뀌는 것은 파일에 쓰는 바이트와 읽는 인코딩뿐이다.

이 수정은 apply_patch.py 가 Solar 공급자와 함께 적용한다. 따로 실행할 필요는 없다.
"""

from __future__ import annotations

# (파일 상대경로, 바꿀 원문, 바꿀 결과) — 각 원문은 파일에 정확히 한 번만 있어야 한다.
WINDOWS_EDITS: list[tuple[str, list[tuple[str, str]]]] = [
    (
        "src/synthex/artifacts.py",
        [
            (
                "return RunManifest.model_validate_json(self.manifest_path.read_text())",
                'return RunManifest.model_validate_json(self.manifest_path.read_text(encoding="utf-8"))',
            ),
            (
                'temporary.write_text(manifest.model_dump_json(indent=2) + "\\n")',
                'temporary.write_text(\n'
                '            manifest.model_dump_json(indent=2) + "\\n", encoding="utf-8", newline="\\n"\n'
                '        )',
            ),
            (
                "            path.write_text(text)",
                '            path.write_text(text, encoding="utf-8", newline="\\n")',
            ),
            (
                "return json.loads(path.read_text())",
                'return json.loads(path.read_text(encoding="utf-8"))',
            ),
        ],
    ),
    (
        "src/synthex/pipeline.py",
        [
            (
                '(store.root / f"{stage}.tree.json").write_text(\n'
                '            json.dumps(trees, indent=2, ensure_ascii=False) + "\\n"\n'
                "        )",
                '(store.root / f"{stage}.tree.json").write_text(\n'
                '            json.dumps(trees, indent=2, ensure_ascii=False) + "\\n",\n'
                '            encoding="utf-8",\n'
                '            newline="\\n",\n'
                "        )",
            ),
        ],
    ),
    (
        "src/synthex/routejson/io.py",
        [
            (
                "        p.write_text(json.dumps(plan, indent=2))\n"
                "    else:\n"
                "        p.write_text(plan_to_yaml(plan))",
                '        p.write_text(json.dumps(plan, indent=2), encoding="utf-8", newline="\\n")\n'
                "    else:\n"
                '        p.write_text(plan_to_yaml(plan), encoding="utf-8", newline="\\n")',
            ),
            (
                "    text = p.read_text()",
                '    text = p.read_text(encoding="utf-8")',
            ),
        ],
    ),
    (
        "src/synthex/cli.py",
        [
            (
                "        destination.write_text(text)",
                '        destination.write_text(text, encoding="utf-8", newline="\\n")',
            ),
            (
                "        return json.loads(source.read_text())",
                '        return json.loads(source.read_text(encoding="utf-8"))',
            ),
        ],
    ),
    (
        "src/synthex/config.py",
        [
            (
                "data = yaml.safe_load(source.read_text())",
                'data = yaml.safe_load(source.read_text(encoding="utf-8"))',
            ),
            (
                "manifest = ExternalAssetManifest.model_validate_json(manifest_path.read_text())",
                "manifest = ExternalAssetManifest.model_validate_json(\n"
                '            manifest_path.read_text(encoding="utf-8")\n'
                "        )",
            ),
        ],
    ),
]

__all__ = ["WINDOWS_EDITS"]
