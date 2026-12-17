# -*- coding: utf-8 -*-
import sys
import io
from pathlib import Path

# UTF-8 출력 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 직접 경로 설정
REPO_ROOT = Path(r"C:\Users\JSD\Desktop\organic_제출")

sys.path.insert(0, str(REPO_ROOT / ".agents" / "skills" / "synthesis-report" / "scripts"))

import importlib
import common
importlib.reload(common)
common.REPO_ROOT = REPO_ROOT

from s11_pages import main

sys.argv = ['s11_pages.py', '--docx', 'report/report.docx', '--pdf', 'report/report.pdf', '--limit', '20']
sys.exit(main())
