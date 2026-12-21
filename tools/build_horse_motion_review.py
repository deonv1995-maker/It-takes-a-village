"""Install the isolated gait pilot into the existing Asset Studio."""
from pathlib import Path
import sys,shutil
root=Path(__file__).resolve().parent
dist=Path(sys.argv[1])
out=dist/'horse-motion';out.mkdir(exist_ok=True)
for name in ['index.html','motion.js','studio.js','walk-preview.mp4']:
    shutil.copy2(root/'horse-motion'/name,out/name)
page=dist/'index.html'
s=page.read_text()
link='<a href="horse-motion/">Horse Motion 11F.9</a>'
if link not in s:
    anchor='<nav class="studio-nav" aria-label="Asset studios">'
    assert anchor in s
    page.write_text(s.replace(anchor,anchor+link,1))
