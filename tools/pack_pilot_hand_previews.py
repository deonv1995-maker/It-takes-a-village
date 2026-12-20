"""Pack rendered hand motion and close-ups into compact WebP assets."""
from PIL import Image
from build_pilot_hands import OUT
import json
m=json.loads((OUT/'manifest.json').read_text())
for key,item in m['assets'].items():
    for clip in item['clips']:
        name=f'{key}-{clip}';count=m['previewFrames'];assert count%6==0
        im=Image.new('RGB',(360*6,300*(count//6)))
        for i in range(count):
            with Image.open(OUT/'frames'/name/f'{i:02}.png') as frame:
                assert frame.size==(360,300);im.paste(frame,(360*(i%6),300*(i//6)))
        im.save(OUT/'previews'/f'{name}-sheet.webp',quality=86)
    for phase in ([0] if item['tool'] else [0,6]):
        name=f'{key}-detail-{phase}'
        with Image.open(OUT/'previews'/f'{name}.png') as im:
            assert im.size==(640,480);im.save(OUT/'previews'/f'{name}.webp',quality=90)
