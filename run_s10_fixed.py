# -*- coding: utf-8 -*-
import sys
import io
from pathlib import Path

# UTF-8 출력 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 직접 경로 설정
REPO_ROOT = Path(r"C:\Users\JSD\Desktop\organic_제출")
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "synthesis-report" / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))

# common 모듈 먼저 로드 및 REPO_ROOT 설정
import common
common.REPO_ROOT = REPO_ROOT

# 이제 s10_docx 임포트 (common 의 REPO_ROOT 가 이미 수정된 상태)
from s10_docx import main

sys.argv = ['s10_docx.py', '--source', 'report/report.md', '--out', 'report/report.docx']
sys.exit(main())
