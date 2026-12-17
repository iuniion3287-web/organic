import json, re
from pathlib import Path

def check_report(md_path):
    md = Path(md_path).read_text(encoding="utf-8")
    lines = md.splitlines()
    # 섹션 번호 확인
    sections = re.findall(r"^##\s*(\d+)\.\s*(.*)", md, re.M)
    print(f"파일: {md_path}")
    print(f"총 문자 수: {len(md)}")
    print(f"총 줄 수: {len(lines)}")
    print(f"섹션 개수: {len(sections)}")
    for num, title in sections:
        print(f"  {num}. {title}")
    print()

check_report("report/vortioxetine.md")
check_report("report/celecoxib.md")
