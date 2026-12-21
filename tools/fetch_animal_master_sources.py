"""Recover the individually licensed upstream source assets by verified SHA256.
Run python tools/fetch_animal_master_sources.py [animal-id ...].
The approved horse lives in art/equine-master/source from Alpha 11F.5.
"""
import hashlib,json,sys,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/animal-master'
assets=json.loads((OUT/'manifest.json').read_text())['assets']
(OUT/'source').mkdir(exist_ok=True)
for key,asset in assets.items():
    if key=='horse' or (len(sys.argv)>1 and key not in sys.argv[1:]):continue
    s=asset['source'];slug=s['url'].rsplit('/',1)[-1];dest=OUT/'source'/s['filename']
    if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==s['sha256']:
        print(key,'already verified');continue
    with urllib.request.urlopen(f'https://mint.gg/free-3d-models/download/{slug}.glb',timeout=60) as response:
        raw=response.read()
    if raw[:4]!=b'glTF' or hashlib.sha256(raw).hexdigest()!=s['sha256']:
        raise RuntimeError(f'{key}: upstream file no longer matches the recorded source; stop for review')
    dest.write_bytes(raw); print(key,'downloaded and verified')
