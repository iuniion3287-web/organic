"""11단계 · 실제 쪽수를 세고 PDF 로 내보낸다

s10_docx.py 가 적는 쪽수는 글자 수로 가늠한 어림이다. 제출 조건이 '최대 20쪽' 이므로
어림으로 넘기지 않고 워드에게 직접 묻는다. 같은 김에 PDF 도 만든다.

워드가 깔려 있어야 한다. 없으면 그렇게 적고 멈춘다. 다른 프로그램으로 대신하지 않는다.
쪽수는 글꼴과 여백에 따라 달라지므로, 다른 기기에서 연 쪽수와 다를 수 있다.

사용: python s11_pages.py [--docx report/report.docx] [--pdf report/report.pdf] [--limit 20]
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
    REPO_ROOT,
    MissingResource,
    append_manifest,
    load_config,
    rel,
    run_record,
    write_json,
)

# 워드를 띄워 쪽수를 세고 PDF 로 내보내는 PowerShell 조각.
# wdStatisticPages = 2, wdExportFormatPDF = 17
PS_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$docx = '{docx}'
$pdf  = '{pdf}'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open($docx, $false, $true)
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $doc.ExportAsFixedFormat($pdf, 17)
    Write-Output "PAGES=$pages"
    Write-Output "WORDS=$words"
    $doc.Close($false)
}} finally {{
    $word.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}}
"""


def copy_destination() -> Path | None:
    """보고서를 한 벌 더 둘 자리. config.json 의 paths.report_copy_to, 없으면 안 한다.

    환경변수 ORGANIC_REPORT_COPY_TO 가 우선한다. 저장소 밖에 둘 수 있는 유일한 자리이고,
    받는 사람의 컴퓨터에는 그 자리가 없을 수 있으므로 없으면 조용히 건너뛴다.
    제출물은 어디까지나 저장소 안의 report/report.pdf 다.
    """
    raw = os.environ.get("ORGANIC_REPORT_COPY_TO")
    if raw is None:
        try:
            raw = load_config().get("paths", {}).get("report_copy_to")
        except MissingResource:
            return None
    if not raw or not str(raw).strip():
        return None
    dest = Path(str(raw)).expanduser()
    if dest.is_dir():
        dest = dest / "report.pdf"
    return dest


def pdf_page_count(pdf: Path) -> int | None:
    """PDF 의 쪽수를 센다. 페이지 트리의 /Count 를 먼저 보고, 없으면 /Type /Page 를 센다."""
    if not pdf.is_file():
        return None
    raw = pdf.read_bytes()
    counts = [int(m) for m in re.findall(rb"/Count\s+(\d+)", raw)]
    if counts:
        return max(counts)
    pages = re.findall(rb"/Type\s*/Page[^s]", raw)
    return len(pages) or None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", default="report/report.docx")
    ap.add_argument("--pdf", default="report/report.pdf")
    ap.add_argument("--limit", type=int, default=20)
    args = ap.parse_args()

    docx = (REPO_ROOT / args.docx).resolve()
    pdf = (REPO_ROOT / args.pdf).resolve()

    if not docx.is_file():
        msg = f"워드 파일이 없다: {rel(docx)}. 먼저 s10_docx.py 를 돌린다."
        append_manifest("docx_conversion", run_record("s11_pages", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1

    script = PS_SCRIPT.format(docx=str(docx), pdf=str(pdf))
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True, text=True, timeout=600,
    )

    if proc.returncode != 0:
        msg = (
            "워드로 쪽수를 세지 못했다. 마이크로소프트 워드가 깔려 있어야 한다.\n"
            f"오류: {(proc.stderr or '').strip()[:300]}"
        )
        append_manifest("docx_conversion", run_record("s11_pages", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1

    word_pages = words = None
    for line in (proc.stdout or "").splitlines():
        if line.startswith("PAGES="):
            word_pages = int(line.split("=", 1)[1].strip())
        elif line.startswith("WORDS="):
            words = int(line.split("=", 1)[1].strip())

    # 쪽수는 내보낸 PDF 를 세어 정한다.
    # 워드의 ComputeStatistics(wdStatisticPages) 는 눈에 보이지 않게 띄운 상태에서
    # 실제 인쇄 결과와 다른 값을 돌려준다. 20쪽이라고 했던 문서가 PDF 로는 12쪽이었다.
    # 제출되는 것은 이 PDF 이고 사람이 워드로 열어 보는 쪽수도 이쪽에 가깝다.
    pages = pdf_page_count(pdf)
    if pages is None:
        pages = word_pages
    if pages is None:
        print("중단: 쪽수를 알아내지 못했다.", file=sys.stderr)
        return 1

    within = pages <= args.limit
    result = {
        "docx": rel(docx),
        "pdf": rel(pdf) if pdf.is_file() else None,
        "pages": pages,
        "pages_counted_from": "PDF" if pdf.is_file() else "Word ComputeStatistics",
        "pages_reported_by_word": word_pages,
        "page_count_note": (
            "워드의 ComputeStatistics 는 보이지 않게 띄운 상태에서 실제와 다른 값을 낸다. "
            "믿을 값은 내보낸 PDF 의 쪽수다."
        ),
        "words": words,
        "limit": args.limit,
        "within_limit": within,
        "measured_by": "내보낸 PDF 의 페이지 객체 수",
        "note": "쪽수는 글꼴과 여백에 따라 달라진다. 다른 기기에서 연 쪽수와 다를 수 있다.",
    }
    path = write_json(REPO_ROOT / "experiment" / "report_build" / "page_count.json", result)
    append_manifest("docx_conversion", run_record(
        "s11_pages", status="ok" if within else "failed",
        pages=pages, limit=args.limit, outputs=[rel(path)],
    ))

    # 제출물은 PDF 하나다. 워드 파일과 원고는 보관 폴더로 옮긴다.
    build = REPO_ROOT / "experiment" / "report_build"
    build.mkdir(parents=True, exist_ok=True)
    moved = []
    for name in ("report.docx", "report.md", "page_count.json"):
        src = REPO_ROOT / "report" / name
        if src.is_file() and src.name != pdf.name:
            shutil.copy2(src, build / name)
            src.unlink()
            moved.append(name)
    result["moved_to_build"] = moved
    result["submission_file"] = rel(pdf)

    # 저장소 밖에 한 벌 더 둔다. 자리가 정해져 있고 그 폴더가 실제로 있을 때만 한다.
    copy_note = None
    dest = copy_destination()
    if dest is not None and pdf.is_file():
        if dest.parent.is_dir():
            shutil.copy2(pdf, dest)
            result["copied_to"] = str(dest)
            copy_note = f"사본 저장: {dest}"
        else:
            result["copied_to"] = None
            copy_note = (
                f"사본을 두지 않았다. 폴더가 없다: {dest.parent}\n"
                "  (config.json 의 paths.report_copy_to 를 네 컴퓨터에 맞게 고치거나 비워 둔다. "
                "제출물은 저장소 안의 report/report.pdf 이므로 비워 두어도 된다.)"
            )
    write_json(REPO_ROOT / "experiment" / "report_build" / "page_count.json", result)

    mark = "제한 안" if within else "제한 초과"
    print(f"실제 쪽수: {pages}쪽 / 제한 {args.limit}쪽 — {mark}")
    if pdf.is_file():
        print(f"PDF 생성: {rel(pdf)}  ← 제출물")
    if result.get("moved_to_build"):
        print(f"보관 폴더로 옮김: {', '.join(result['moved_to_build'])} → experiment/report_build/")
    if copy_note:
        print(copy_note)
    if not within:
        print(f"{pages - args.limit}쪽 넘는다. SKILL.md 의 절별 예산을 줄이고 다시 생성한다.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
