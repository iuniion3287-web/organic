import json
from pathlib import Path

ce = json.loads(Path("out/celecoxib_imgs.json").read_text(encoding="utf-8"))
vo = json.loads(Path("out/vortioxetine_imgs.json").read_text(encoding="utf-8"))

print("celecoxib images:")
for name, v in ce.items():
    print(f"  {name}: caption='{v.get('caption','')}'", "len_uri=", len(v.get('uri','')))

print("\nvortioxetine images:")
for name, v in vo.items():
    print(f"  {name}: caption='{v.get('caption','')}'", "len_uri=", len(v.get('uri','')))
