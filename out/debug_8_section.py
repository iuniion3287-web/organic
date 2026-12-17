import json, re
from pathlib import Path

md = Path("report/celecoxib.md").read_text(encoding="utf-8")
print("섹션 8 html 프리뷰:")
start = md.find("## 8.")
end = md.find("## 9.")
print(md[start:end][:1500])
