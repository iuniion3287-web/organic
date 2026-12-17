# -*- coding: utf-8 -*-
"""직접 PDF 생성 실행"""
import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

REPO_ROOT = Path(r"C:\Users\JSD\Desktop\organic_제출")
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "synthesis-report" / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))

# common 모듈 임포트 및 REPO_ROOT 설정
import common
common.REPO_ROOT = REPO_ROOT

# s11_pages 임포트 및 실행
from s11_pages import main

sys.argv = ['s11_pages.py', '--docx', 'report/report.docx', '--pdf', 'report/report.pdf', '--limit', '20']
sys.exit(main())
