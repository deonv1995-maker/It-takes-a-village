"""Install isolated anatomical rig review and fix older mobile shader precision."""
from pathlib import Path
import sys,shutil
root=Path(__file__).resolve().parent
dist=Path(sys.argv[1]);out=dist/'horse-rig';out.mkdir(exist_ok=True)
for name in ['index.html','rig.js','studio.js']:
    shutil.copy2(root/'horse-rig'/name,out/name)
for name in ['rest','fore','hind','graze','drink','jaw']:
    for view in ['model','skeleton','overlay']:
        shutil.copy2(root/'horse-rig'/f'{name}-{view}.jpg',out/f'{name}-{view}.jpg')
for folder in ['horse-motion','horse-motion-2','horse-motion-3','horse-motion-4']:
    shader=dist/folder/'studio.js'
    if shader.exists():
        s=shader.read_text()
        fixed=s.replace('uniform int kind;','uniform highp int kind;')
        if fixed!=s:shader.write_text(fixed)
page=dist/'index.html';s=page.read_text();link='<a href="horse-rig/">Horse Anatomy 11F.11b</a>'
if link not in s:
    anchor='<nav class="studio-nav" aria-label="Asset studios">'
    assert anchor in s
    page.write_text(s.replace(anchor,anchor+link,1))
