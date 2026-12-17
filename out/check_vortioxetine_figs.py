
import json, re, base64, asyncio
from pathlib import Path
from io import BytesIO

img_dir = Path("experiment/vortioxetine/figures")
print("vortioxetine figures dir:", img_dir)
print("exists:", img_dir.exists())
if img_dir.exists():
    capl = "experiment/vortioxetine/figures/captions.json"
    if Path(capl).exists():
        print(json.dumps(json.loads(Path(capl).read_text(encoding="utf-8")), indent=2, ensure_ascii=False))
    else:
        print("missing captions for vortioxetine")
