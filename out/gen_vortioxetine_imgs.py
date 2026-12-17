
import json, re, base64, asyncio
from pathlib import Path
from io import BytesIO

img_dir = Path("experiment/vortioxetine/figures")
out_dir = Path("out")
out_dir.mkdir(exist_ok=True)

imgs = {}
for p in sorted(img_dir.glob("*.png")):
    b64 = base64.b64encode(p.read_bytes()).decode()
    data_uri = f"data:image/png;base64,{b64}"
    cap = ""
    cap_path = img_dir / "captions.json"
    if cap_path.exists():
        caps = json.loads(cap_path.read_text(encoding="utf-8"))
        name = p.stem
        for r in caps.get("rows", []):
            if str(r.get("file")) == p.name:
                cap = r.get("caption", "")
                break
    imgs[p.name] = {"uri": data_uri, "caption": cap}

for name, v in imgs.items():
    print(name, "caption:", v["caption"][:60])

out = out_dir / "vortioxetine_imgs.json"
out.write_text(json.dumps(imgs, indent=2, ensure_ascii=False), encoding="utf-8")
print("wrote", out, "keys:", list(imgs.keys()))
