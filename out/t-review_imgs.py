from pathlib import Path
import json, base64

for tag, cap_path, img_dir in [
    (('celecoxib', 'experiment/celecoxib/figures/captions.json', 'experiment/celecoxib/figures')),
    (('vortioxetine', 'experiment/vortioxetine/figures/captions.json', 'experiment/vortioxetine/figures')),
]:
    cap_path, img_dir = cap_path, img_dir
    caps = json.loads(Path(cap_path).read_text(encoding='utf-8'))
    print('===', tag, '===')
    for f in Path(img_dir).glob('*.png'):
        b64 = base64.b64encode(f.read_bytes()).decode()
        data_uri = 'data:image/png;base64,' + b64
        cap = ''
        for r in caps.get('figures', []):
            rel = 'experiment/' + str(f.relative_to(Path('.')))
            if r.get('file') == rel:
                cap = r.get('caption', '')
                break
        print(f.name)
        print('  cap:', cap)
        print('  len_uri:', len(data_uri))
