"""Validate the motion inspector and every model and frame sheet it references."""
from pathlib import Path
import json,sys,hashlib,re
from PIL import Image
from build_animation import OUT
dist=Path(sys.argv[1]);m=json.loads((OUT/'manifest.json').read_text());page=(dist/'animation-gallery/index.html').read_text()
assert 'href="animation-gallery/"' in (dist/'index.html').read_text()
assert json.loads(re.search(r'id="motion">(.*?)</script>',page,re.S)[1])==m
for k,v in m['assets'].items():
 for lod in v['lods']:
  name=Path(lod['path']).name
  assert hashlib.sha256((dist/'animation-models'/name).read_bytes()).hexdigest()==lod['sha256']
 for c in v['clips']:
  img=Image.open(dist/'animation-previews'/f'{k}-{c}-sheet.webp')
  assert img.size==(360*6,300*(m['previewFrames']//6))
print('PASS',len(m['assets']),'models,',sum(len(v['clips']) for v in m['assets'].values()),'frame sheets and all GLB links')
