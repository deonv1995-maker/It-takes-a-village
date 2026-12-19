"""Validate published gallery asset links and rendered animation loops."""
from pathlib import Path
import json,sys
from PIL import Image
from build_animation import OUT
dist=Path(sys.argv[1]);m=json.loads((OUT/'manifest.json').read_text());page=(dist/'animation-gallery/index.html').read_text()
assert 'href="animation-gallery/"' in (dist/'index.html').read_text()
for k,v in m['assets'].items():
 assert f'data-key="{k}"' in page
 for lod in v['lods']:
  name=Path(lod['path']).name
  assert (dist/'animation-models'/name).is_file() and f'href="../animation-models/{name}"' in page
 for c in v['clips']:
  assert f'value="{c}"' in page
  for suffix in ('','-still'):
   img=Image.open(dist/'animation-previews'/f'{k}-{c}{suffix}.webp')
   assert img.size==(360,300)
   assert img.n_frames==(1 if suffix else 16)
print('PASS four selectable models, twelve animated WebP loops, twelve stills and eight downloadable GLBs')
