"""11단계 · 실제 쪽수를 세고 PDF 로 내보낸다

s10_docx.py 가 적는 쪽수는 글자 수로 가늠한 어림이다. 제출 조건이 '최대 20쪽' 이므로
어림으로 넘기지 않고 워드에게 직접 묻는다. 같은 김에 PDF 도 만든다.

워드로 내보내는 것이 먼저다. 워드가 없으면 LibreOffice 로 내보낸다. 둘 다 글꼴을 PDF 안에
심으므로 한글이 깨지지 않는다. 파이썬으로 PDF 를 그리는 라이브러리(reportlab 따위)는
쓰지 않는다. 기본 글꼴에 한글 글자가 없어 모든 글자가 네모로 나온다.

둘 다 없으면 그렇게 적고 멈춘다. 다른 방법으로 대신하지 않는다.
쪽수는 글꼴과 여백에 따라 달라지므로, 다른 기기에서 연 쪽수와 다를 수 있다.

사용: python s11_pages.py [--docx report/report.docx] [--pdf report/report.pdf] [--limit 20]
      [--converter auto|word|soffice]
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


SOFFICE_CANDIDATES = (
    "soffice.com", "soffice", "libreoffice",
    r"C:\Program Files\LibreOffice\program\soffice.com",
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    "/usr/bin/soffice", "/usr/bin/libreoffice",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
)


def find_soffice() -> str | None:
    """LibreOffice 실행 파일을 찾는다. PATH 를 먼저 보고, 흔한 설치 자리를 본다."""
    for name in SOFFICE_CANDIDATES:
        found = shutil.which(name)
        if found:
            return found
        if Path(name).is_file():
            return name
    return None


def export_with_word(docx: Path, pdf: Path) -> tuple[int | None, int | None, str | None]:
    """워드로 PDF 를 내보내고 쪽수·낱말수를 받아 온다. 셋째 값은 실패 사유다."""
    script = PS_SCRIPT.format(docx=str(docx), pdf=str(pdf))
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, timeout=600,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        return None, None, f"{type(e).__name__}: 파워셸로 워드를 부르지 못했다."
    if proc.returncode != 0:
        return None, None, (proc.stderr or "").strip()[:300]

    pages = words = None
    for line in (proc.stdout or "").splitlines():
        if line.startswith("PAGES="):
            pages = int(line.split("=", 1)[1].strip())
        elif line.startswith("WORDS="):
            words = int(line.split("=", 1)[1].strip())
    return pages, words, None


def export_with_soffice(docx: Path, pdf: Path, exe: str) -> str | None:
    """LibreOffice 로 PDF 를 내보낸다. 실패하면 사유를 돌려준다.

    내보낸 파일 이름은 원본의 줄기 + .pdf 다. 원하는 이름과 다르면 옮긴다.
    쪽수는 세어 주지 않으므로 내보낸 PDF 를 세어 쓴다.
    """
    pdf.parent.mkdir(parents=True, exist_ok=True)
    try:
        proc = subprocess.run(
            [exe, "--headless", "--norestore", "--convert-to", "pdf",
             "--outdir", str(pdf.parent), str(docx)],
            capture_output=True, text=True, timeout=600,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        return f"{type(e).__name__}: LibreOffice 를 부르지 못했다."
    produced = pdf.parent / (docx.stem + ".pdf")
    if produced != pdf and produced.is_file():
        produced.replace(pdf)
    if not pdf.is_file():
        return (
            f"LibreOffice 가 PDF 를 내놓지 않았다 (종료 {proc.returncode}). "
            f"{(proc.stderr or proc.stdout or '').strip()[:300]}"
        )
    return None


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
    ap.add_argument("--converter", choices=("auto", "word", "soffice"), default="auto",
                    help="auto: 워드를 먼저 쓰고 없으면 LibreOffice")
    args = ap.parse_args()

    docx = (REPO_ROOT / args.docx).resolve()
    pdf = (REPO_ROOT / args.pdf).resolve()

    if not docx.is_file():
        msg = f"워드 파일이 없다: {rel(docx)}. 먼저 s10_docx.py 를 돌린다."
        append_manifest("docx_conversion", run_record("s11_pages", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1

    word_pages = words = None
    converter = None
    word_error = soffice_error = None

    if args.converter in ("auto", "word"):
        word_pages, words, word_error = export_with_word(docx, pdf)
        if word_error is None:
            converter = "Microsoft Word"
        elif args.converter == "word":
            msg = f"워드로 내보내지 못했다.\n오류: {word_error}"
            append_manifest("docx_conversion", run_record("s11_pages", status="failed", error=msg))
            print(f"중단: {msg}", file=sys.stderr)
            return 1

    if converter is None and args.converter in ("auto", "soffice"):
        # 워드가 없는 컴퓨터를 위한 두 번째 길이다. LibreOffice 도 글꼴을 PDF 안에 심는다.
        exe = find_soffice()
        if exe is None:
            soffice_error = "LibreOffice 를 찾지 못했다."
        else:
            soffice_error = export_with_soffice(docx, pdf, exe)
            if soffice_error is None:
                converter = f"LibreOffice ({exe})"

    if converter is None:
        msg = (
            "PDF 로 내보내지 못했다. 마이크로소프트 워드나 LibreOffice 둘 중 하나가 있어야 한다.\n"
            f"  워드: {word_error or '쓰지 않음'}\n"
            f"  LibreOffice: {soffice_error or '쓰지 않음'}\n"
            "  LibreOffice 는 https://www.libreoffice.org 에서 받을 수 있고, 공짜다.\n"
            "  깐 뒤 이 스크립트를 다시 돌리면 된다. report/report.docx 는 이미 만들어져 있다.\n"
            "  파이썬으로 PDF 를 그리지 마라. 기본 글꼴에 한글이 없어 글자가 모두 네모로 나온다."
        )
        append_manifest("docx_conversion", run_record("s11_pages", status="failed", error=msg))
        print(f"중단: {msg}", file=sys.stderr)
        return 1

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
        "converter": converter,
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
    if dest is not None and pdf.is_file() and not within:
        # 쪽수가 넘은 PDF 는 낼 수 없다. 그것을 바탕화면에 떨궈 두면 다 된 것처럼 보인다.
        # 실제로 24쪽짜리가 사본으로 나가 앉은 일이 있었다. 줄여서 다시 만든 뒤에 둔다.
        dest = None
        copy_note = (
            f"사본을 두지 않았다. {pages}쪽이라 제출할 수 없다. "
            "줄여서 다시 만든 뒤에 사본이 나간다."
        )
    if dest is not None and pdf.is_file():
        if dest.parent.is_dir():
            shutil.copy2(pdf, dest)
            # 이 기록은 저장소에 함께 올라간다. 사본이 어느 컴퓨터의 어느 폴더에 있는지는
            # 받는 사람에게 쓸모가 없고 집 주소만 알려 주는 꼴이므로, 이름만 남긴다.
            # 어디에 두었는지는 화면에만 적는다.
            result["copied_as"] = dest.name
            copy_note = f"사본 저장: {dest}"
        else:
            result["copied_as"] = None
            copy_note = (
                f"사본을 두지 않았다. 폴더가 없다: {dest.parent}\n"
                "  (config.json 의 paths.report_copy_to 를 네 컴퓨터에 맞게 고치거나 비워 둔다. "
                "제출물은 저장소 안의 report/report.pdf 이므로 비워 두어도 된다.)"
            )
    write_json(REPO_ROOT / "experiment" / "report_build" / "page_count.json", result)

    mark = "제한 안" if within else "제한 초과"
    print(f"실제 쪽수: {pages}쪽 / 제한 {args.limit}쪽 — {mark}")
    if pdf.is_file():
        print(f"PDF 생성: {rel(pdf)}  ← 제출물 ({converter} 로 내보냄)")
    if result.get("moved_to_build"):
        print(f"보관 폴더로 옮김: {', '.join(result['moved_to_build'])} → experiment/report_build/")
    if copy_note:
        print(copy_note)
    if not within:
        print(
            f"중단: {pages}쪽이라 {pages - args.limit}쪽 넘는다. 손으로 문단을 고쳐 줄이지 마라.\n"
            "  아래를 돌리면 절 하나씩 줄여 준다. 그다음 s10_docx.py 와 이 스크립트를 다시 돌린다.\n"
            "    python skill/synthesis-report/scripts/s12_trim.py\n"
            "    python skill/synthesis-report/scripts/s10_docx.py\n"
            "    python skill/synthesis-report/scripts/s11_pages.py",
            file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
