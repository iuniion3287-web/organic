import json, base64, re
from pathlib import Path

for tag, cap_path, img_dir, md_path in [
    ("celecoxib", "experiment/celecoxib/figures/captions.json", "experiment/celecoxib/figures", "report/celecoxib.md"),
    ("vortioxetine", "experiment/vortioxetine/figures/captions.json", "experiment/vortioxetine/figures", "report/vortioxetine.md"),
]:
    caps = json.loads(Path(cap_path).read_text(encoding="utf-8"))
    md = Path(md_path).read_text(encoding="utf-8")
    print("===", tag, "===")
    for entry in caps.get("figures", []):
        fpath = Path(entry["file"])
        name = fpath.name
        cap = entry.get("caption", "")
        found = f"![{re.escape(cap)}]({entry['file']})" in md or f"![{re.escape(cap)}](experiment/{tag}/figures/{name})" in md or f"experiment/{tag}/figures/{name}" in md
        print(f"  {name}: caption={cap[:40]} | in_md={found}")
    print()
