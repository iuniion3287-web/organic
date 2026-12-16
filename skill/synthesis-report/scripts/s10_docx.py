"""10단계 · 보고서를 DOCX 로 바꾼다

제출 형식이 DOCX 또는 PDF 이고 최대 20쪽이다. 하네스가 쓴 `report/report.md` 를
워드 문서로 옮긴다. 글은 바꾸지 않는다. 옮겨 담기만 한다.

문체나 내용을 고쳐야 하면 이 스크립트가 아니라 SKILL.md 를 고치고 다시 생성한다.
사람이 보고서 본문을 직접 손대지 않는 것이 이 과제의 조건이다.

사용: python s10_docx.py [--source report/report.md] [--out report/report.docx]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    MissingResource,
    REPO_ROOT,
    append_manifest,
    rel,
    run_record,
)

IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\s*\|?[\s:|-]+\|[\s:|-]*$")


def split_table_row(line: str) -> list[str]:
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def add_image(doc, path_text: str, caption: str, base: Path) -> bool:
    """그림을 넣는다. 파일이 없으면 넣지 않고 그 사실을 본문에 적는다."""
    from docx.shared import Inches

    candidate = (base / path_text).resolve() if not Path(path_text).is_absolute() else Path(path_text)
    if not candidate.is_file():
        doc.add_paragraph(f"[그림 파일을 찾지 못했다: {path_text}]")
        return False
    try:
        doc.add_picture(str(candidate), width=Inches(5.5))
    except Exception as e:  # 손상된 그림 파일
        doc.add_paragraph(f"[그림을 넣지 못했다: {path_text} — {type(e).__name__}]")
        return False
    if caption:
        p = doc.add_paragraph(caption)
        p.style = doc.styles["Caption"] if "Caption" in [s.name for s in doc.styles] else p.style
    return True


def convert(source: Path, out: Path) -> dict:
    try:
        from docx import Document
    except ImportError as e:
        raise MissingResource(
            "python-docx 가 없다. `pip install python-docx` 로 설치한다."
        ) from e

    if not source.is_file():
        raise MissingResource(
            f"보고서 원고가 없다: {rel(source)}\n"
            "하네스가 스킬을 따라 report/report.md 를 먼저 만들어야 한다."
        )

    lines = source.read_text(encoding="utf-8").splitlines()
    doc = Document()
    base = REPO_ROOT

    images_ok = images_missing = tables = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        m = HEADING_RE.match(stripped)
        if m:
            level = min(len(m.group(1)), 4)
            doc.add_heading(m.group(2).strip(), level=level)
            i += 1
            continue

        # 표: 머리줄 다음에 구분줄이 오는 꼴만 표로 본다
        if stripped.startswith("|") and i + 1 < len(lines) and TABLE_SEP_RE.match(lines[i + 1]):
            header = split_table_row(stripped)
            body = []
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                body.append(split_table_row(lines[j]))
                j += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            for c, text in enumerate(header):
                table.rows[0].cells[c].text = text
            for row in body:
                cells = table.add_row().cells
                for c in range(len(header)):
                    cells[c].text = row[c] if c < len(row) else ""
            tables += 1
            i = j
            continue

        img = IMAGE_RE.search(stripped)
        if img and stripped.startswith("!["):
            if add_image(doc, img.group(2).strip(), img.group(1).strip(), base):
                images_ok += 1
            else:
                images_missing += 1
            i += 1
            continue

        if stripped.startswith(("- ", "* ")):
            doc.add_paragraph(stripped[2:].strip(), style="List Bullet")
            i += 1
            continue
        if re.match(r"^\d+\.\s", stripped):
            doc.add_paragraph(re.sub(r"^\d+\.\s*", "", stripped), style="List Number")
            i += 1
            continue

        # 마크다운 강조 표시는 워드로 옮기면서 뗀다
        doc.add_paragraph(re.sub(r"\*\*|__|`", "", stripped))
        i += 1

    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))

    # 쪽수는 워드가 열 때 정해지므로 여기서는 어림만 한다.
    # 한글 본문 한 쪽에 약 1,100자, 그림 한 장이 약 3분의 1쪽을 차지한다고 본다.
    body_chars = sum(len(p.text) for p in doc.paragraphs)
    estimated_pages = round(body_chars / 1100 + images_ok / 3 + tables * 0.3, 1)

    return {
        "estimated_pages": estimated_pages,
        "page_limit": 20,
        "within_limit": estimated_pages <= 20,
        "page_note": "워드가 실제로 매기는 쪽수와 다를 수 있다. 제출 전에 직접 열어 확인한다.",
        "source": rel(source),
        "output": rel(out),
        "images_embedded": images_ok,
        "images_missing": images_missing,
        "tables": tables,
        "source_lines": len(lines),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="report/report.md")
    ap.add_argument("--out", default="report/report.docx")
    args = ap.parse_args()

    try:
        result = convert(REPO_ROOT / args.source, REPO_ROOT / args.out)
    except MissingResource as e:
        append_manifest("docx_conversion", run_record("s10_docx", status="failed", error=str(e)))
        print(f"중단: {e}", file=sys.stderr)
        return 1

    append_manifest("docx_conversion", run_record("s10_docx", status="ok", **result))
    missing_note = f" (못 찾은 그림 {result['images_missing']}개)" if result["images_missing"] else ""
    print(f"DOCX 생성: {result['output']} · 그림 {result['images_embedded']}개"
          f"{missing_note} · 표 {result['tables']}개 · 약 {result['estimated_pages']}쪽(어림)")
    if not result["within_limit"]:
        print(f"20쪽 제한을 넘을 수 있다 (어림 {result['estimated_pages']}쪽). "
              "줄이려면 SKILL.md 를 고쳐 다시 생성한다.", file=sys.stderr)
    if result["images_missing"]:
        print("그림을 못 찾았다면 보고서가 적은 경로가 저장소 루트 기준인지 확인한다.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
