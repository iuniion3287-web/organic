
import json, base64
from pathlib import Path

img_dir = Path("experiment/celecoxib/figures")
cap_path = Path("experiment/celecoxib/figures/captions.json")
caps = json.loads(cap_path.read_text(encoding="utf-8"))

imgs = {}
for entry in caps.get("figures", []):
    fpath = Path(entry["file"])
    p = img_dir / fpath.name
    if not p.exists():
        p = img_dir / entry["file"].rsplit("/", 1)[-1]
    if not p.exists():
        print("missing", entry["file"])
        continue
    b64 = base64.b64encode(p.read_bytes()).decode()
    imgs[p.name] = {
        "uri": "data:image/png;base64," + b64,
        "caption": entry.get("caption", ""),
        "source": entry.get("source",""),
        "forward_step": entry.get("forward_step"),
        "file": entry["file"]
    }

print("celecoxib imgs keys:", list(imgs.keys()))
import os
os.makedirs("out", exist_ok=True)
Path("out/celecoxib_imgs.json").write_text(json.dumps(imgs, indent=2, ensure_ascii=False), encoding="utf-8")

img_dir2 = Path("experiment/vortioxetine/figures")
cap_path2 = Path("experiment/vortioxetine/figures/captions.json")
caps2 = json.loads(cap_path2.read_text(encoding="utf-8"))

imgs2 = {}
for entry in caps2.get("figures", []):
    fpath = Path(entry["file"])
    p = img_dir2 / fpath.name
    if not p.exists():
        p = img_dir2 / entry["file"].rsplit("/", 1)[-1]
    if not p.exists():
        print("missing", entry["file"])
        continue
    b64 = base64.b64encode(p.read_bytes()).decode()
    imgs2[p.name] = {
        "uri": "data:image/png;base64," + b64,
        "caption": entry.get("caption", ""),
        "source": entry.get("source",""),
        "forward_step": entry.get("forward_step"),
        "file": entry["file"]
    }

print("vortioxetine imgs keys:", list(imgs2.keys()))
Path("out/vortioxetine_imgs.json").write_text(json.dumps(imgs2, indent=2, ensure_ascii=False), encoding="utf-8")
