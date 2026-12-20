"""Publish one mobile motion inspector with no WebGL dependency."""
from pathlib import Path
import json, shutil

ROOT = Path(__file__).resolve().parents[1]


def build_animation_gallery(dist):
    src = ROOT/'art/animation'
    manifest = json.loads((src/'manifest.json').read_text())
    gallery = dist/'animation-gallery'
    models = dist/'animation-models'
    previews = dist/'animation-previews'
    for folder in (gallery, models, previews):
        folder.mkdir(exist_ok=True)
    for key, entry in manifest['assets'].items():
        for lod in entry['lods']:
            shutil.copy2(ROOT/lod['path'], models)
        for clip in entry['clips']:
            shutil.copy2(src/'previews'/f'{key}-{clip}-sheet.webp', previews)
    template = (ROOT/'tools/animation_gallery.html').read_text()
    payload = json.dumps(manifest, separators=(',', ':')).replace('<', r'\u003c')
    (gallery/'index.html').write_text(template.replace('__MOTION_DATA__', payload))
    index = dist/'index.html'
    page = index.read_text()
    nav = '<nav class="studio-nav" aria-label="Asset studios">'
    if 'href="animation-gallery/"' not in page:
        page = page.replace(nav, nav+'<a href="animation-gallery/">Animation</a>', 1)
    assert 'href="animation-gallery/"' in page
    index.write_text(page)
