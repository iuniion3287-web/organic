import json, re
from pathlib import Path

md = Path("report/celecoxib.md").read_text(encoding="utf-8")
target = "표적 분자 셀레콕시브 (Celecoxib), PubChem CID 2662"
print("celecoxib target.png caption in md:", target in md)
print("example md snippet:", [line for line in md.splitlines() if 'target.png' in line][:3])
