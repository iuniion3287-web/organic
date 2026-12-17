import json
from pathlib import Path
img_map = {
    "celecoxib": json.loads(Path("out/celecoxib_imgs.json").read_text(encoding="utf-8")),
    "vortioxetine": json.loads(Path("out/vortioxetine_imgs.json").read_text(encoding="utf-8")),
}
for tag, m in img_map.items():
    print("===", tag, "===")
    for name, v in m.items():
        print(name, "|", v.get("caption",""))
        print("uri_len:", len(v.get("uri","")))
