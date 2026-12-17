from pathlib import Path
import json

cap_path = "experiment/vortioxetine/figures/captions.json"
caps = json.loads(Path(cap_path).read_text(encoding="utf-8"))
for r in caps.get("figures", []):
    print(r["file"], "|", r.get("caption",""))