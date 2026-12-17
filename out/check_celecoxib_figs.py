
import json, re, base64, asyncio
from pathlib import Path
from io import BytesIO

img_dir = Path("experiment/celecoxib/figures")
out_img_dir = Path("report/figures") / "celecoxib"
out_img_dir.mkdir(parents=True, exist_ok=True)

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
    dest = out_img_dir / p.name
    dest.write_bytes(p.read_bytes())
    imgs[p.name] = {"dest": str(dest.relative_to(out_dir:=Path("report"))), "caption": cap}

cap_path = img_dir / "captions.json"
print(cap_path)
if cap_path.exists():
    print(json.dumps(json.loads(cap_path.read_text(encoding="utf-8")), indent=2, ensure_ascii=False))
else:
    print("missing")
