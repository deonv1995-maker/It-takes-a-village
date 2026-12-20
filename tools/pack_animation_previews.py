"""Pack native Blender renders into one seekable WebP sheet per clip."""
import json
import subprocess
import sys
from build_animation import OUT

manifest = json.loads((OUT/'manifest.json').read_text())
selected = set(sys.argv[1:])
for key, spec in manifest['assets'].items():
    if selected and key not in selected:
        continue
    for clip in spec['clips']:
        name = f'{key}-{clip}'
        directory = OUT/'previews'/name
        count = manifest['previewFrames']
        assert count % 6 == 0
        assert all((directory/f'{i:02}.png').exists() for i in range(count))
        output = directory.with_name(name+'-sheet.webp')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(directory/'%02d.png'),
                        '-vf', f'tile=6x{count//6}', '-frames:v', '1', '-c:v', 'libwebp',
                        '-quality', '86', str(output)], check=True)
        print(name, output.stat().st_size, flush=True)
