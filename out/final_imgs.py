import json
from pathlib import Path
import base64

def main():
    out = Path("out")
    out.mkdir(exist_ok=True)
    for tag, cap_path, img_dir in [
        ("celecoxib", "experiment/celecoxib/figures/captions.json", "experiment/celecoxib/figures"),
        ("vortioxetine", "experiment/vortioxetine/figures/captions.json", "experiment/vortioxetine/figures"),
    ]:
        caps = json.loads(Path(cap_path).read_text(encoding="utf-8"))
        local = {}
        for entry in caps.get("figures", []):
            fpath = Path(entry["file"])
            name = fpath.name
            p = Path(img_dir) / name
            if not p.exists():
                p = Path(img_dir) / entry["file"].rsplit("/", 1)[-1]
            if not p.exists():
                print("missing", entry["file"])
                continue
            b64 = base64.b64encode(p.read_bytes()).decode()
            local[name] = {
                "uri": "data:image/png;base64," + b64,
                "caption": entry.get("caption", ""),
                "source": entry.get("source",""),
                "forward_step": entry.get("forward_step"),
                "file": entry["file"]
            }
        out_path = out / f"{tag}_imgs.json"
        out_path.write_text(json.dumps(local, indent=2, ensure_ascii=False), encoding="utf-8")
        print("wrote", out_path.name, sorted(local.keys()))

if __name__ == "__main__":
    main()
