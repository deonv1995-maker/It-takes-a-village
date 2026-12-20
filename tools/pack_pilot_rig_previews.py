"""Pack per-character, per-LOD native renders; intermediate frames are not tracked."""
from PIL import Image
from build_pilot_rig import OUT
import json
m=json.loads((OUT/'manifest.json').read_text())
(OUT/'previews').mkdir(exist_ok=True)
for key,item in m['assets'].items():
    for lod in (0,1):
        for clip in item['clips']+['walk-side']:
            name=f'{key}-lod{lod}-{clip}'
            count=m['previewFrames'];assert count%6==0
            out=Image.new('RGB',(360*6,300*(count//6)))
            for i in range(count):
                with Image.open(OUT/'frames'/name/f'{i:02}.png') as im:
                    assert im.size==(360,300);out.paste(im,(360*(i%6),300*(i//6)))
            out.save(OUT/'previews'/f'{name}-sheet.webp',quality=85)
