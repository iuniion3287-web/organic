"""11단계 · 실제 쪽수를 세고 PDF 로 내보낸다

s10_docx.py 가 적는 쪽수는 글자 수로 가늠한 어림이다. 제출 조건이 '최대 20쪽' 이므로
어림으로 넘기지 않고 워드에게 직접 묻는다. 같은 김에 PDF 도 만든다.

워드가 깔려 있어야 한다. 없으면 그렇게 적고 멈춘다. 다른 프로그램으로 대신하지 않는다.
쪽수는 글꼴과 여백에 따라 달라지므로, 다른 기기에서 연 쪽수와 다를 수 있다.

사용: python s11_pages.py [--docx report/report.docx] [--pdf report/report.pdf] [--limit 20]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    REPO_ROOT,
    append_manifest,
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

    pages = words = None
    for line in (proc.stdout or "").splitlines():
        if line.startswith("PAGES="):
            pages = int(line.split("=", 1)[1].strip())
        elif line.startswith("WORDS="):
            words = int(line.split("=", 1)[1].strip())

    if pages is None:
        print("중단: 워드가 쪽수를 돌려주지 않았다.", file=sys.stderr)
        return 1

    within = pages <= args.limit
    result = {
        "docx": rel(docx),
        "pdf": rel(pdf) if pdf.is_file() else None,
        "pages": pages,
        "words": words,
        "limit": args.limit,
        "within_limit": within,
        "measured_by": "Microsoft Word ComputeStatistics(wdStatisticPages)",
        "note": "쪽수는 글꼴과 여백에 따라 달라진다. 다른 기기에서 연 쪽수와 다를 수 있다.",
    }
    path = write_json(REPO_ROOT / "report" / "page_count.json", result)
    append_manifest("docx_conversion", run_record(
        "s11_pages", status="ok" if within else "failed",
        pages=pages, limit=args.limit, outputs=[rel(path)],
    ))

    mark = "제한 안" if within else "제한 초과"
    print(f"실제 쪽수: {pages}쪽 / 제한 {args.limit}쪽 — {mark}")
    if pdf.is_file():
        print(f"PDF 생성: {rel(pdf)}")
    if not within:
        print(f"{pages - args.limit}쪽 넘는다. SKILL.md 의 절별 예산을 줄이고 다시 생성한다.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
