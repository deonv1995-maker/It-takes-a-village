"""Pack reproducible Blender frames into compact WebP loops and stills."""
import json
from PIL import Image
from build_animation import OUT
m=json.loads((OUT/'manifest.json').read_text())
for key,spec in m['assets'].items():
 for clip in spec['clips']:
  name=f'{key}-{clip}';directory=OUT/'previews'/name
  frames=[Image.open(p).convert('RGB') for p in sorted(directory.glob('*.png'))]
  assert len(frames)==16,(name,len(frames))
  milliseconds=round(m['clips'][clip]['seconds']*1000)
  timing=[round((i+1)*milliseconds/len(frames))-round(i*milliseconds/len(frames)) for i in range(len(frames))]
  frames[0].save(OUT/'previews'/f'{name}-still.webp',quality=85,method=6)
  frames[0].save(OUT/'previews'/f'{name}.webp',save_all=True,append_images=frames[1:],duration=timing,loop=0,quality=78,method=6)
  print(name,(OUT/'previews'/f'{name}.webp').stat().st_size)
