import json, base64, subprocess, sys
from pathlib import Path
from io import BytesIO

def main():
    import json
    from pathlib import Path
    import base64

    out_dir = Path("out")
    out_dir.mkdir(exist_ok=True)

    img_map = {}
    for tag, cap_path, img_dir in [
        ("celecoxib", "experiment/celecoxib/figures/captions.json", "experiment/celecoxib/figures"),
        ("vortioxetine", "experiment/vortioxetine/figures/captions.json", "experiment/vortioxetine/figures"),
    ]:
        caps = json.loads(Path(cap_path).read_text(encoding="utf-8"))
        for entry in caps.get("figures", []):
            fpath = Path(entry["file"])
            name = fpath.name
            p = Path(img_dir) / name
            if not p.exists():
                p = Path(img_dir) / entry["file"].rsplit("/", 1)[-1]
            if not p.exists():
                continue
            b64 = base64.b64encode(p.read_bytes()).decode()
            img_map.setdefault(tag, {})[name] = {
                "uri": "data:image/png;base64," + b64,
                "caption": entry.get("caption", ""),
        # save
        out = out_dir / f"{tag}_imgs.json"
        out.write_text(json.dumps(img_map[tag], indent=2, ensure_ascii=False), encoding="utf-8")
        print("wrote", out, list(img_map[tag].keys()))

if __name__ == "__main__":
    main()
