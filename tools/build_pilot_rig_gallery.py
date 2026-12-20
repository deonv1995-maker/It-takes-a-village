"""Reuse the motion inspector UI in an isolated pilot animation review."""
import json,shutil,sys
from pathlib import Path
from build_pilot_rig import ROOT,OUT
def build(dist):
    dist=Path(dist);target=dist/'character-pilot-rig'
    for folder in ('models','previews'):(target/folder).mkdir(parents=True,exist_ok=True)
    m=json.loads((OUT/'manifest.json').read_text())
    for key,item in m['assets'].items():
        for i,lod in enumerate(item['lods']):
            shutil.copy2(ROOT/lod['path'],target/'models')
            for clip in item['clips']+['walk-side']:
                name=f'{key}-lod{i}-{clip}-sheet.webp'
                shutil.copy2(OUT/'previews'/name,target/'previews')
    s=(ROOT/'tools/animation_gallery.html').read_text()
    s=s.replace('Motion studies · It Takes a Village','Character motion pilot · It Takes a Village').replace('It Takes a Village · 11D.2','It Takes a Village · 11E.3a').replace('<h1>Motion studies</h1>','<h1>Character motion pilot</h1>')
    s=s.replace('<nav id="clips"', '<label><span>Detail level</span><select id="lod"><option value="0">LOD 0 · Near</option><option value="1">LOD 1 · Distant</option></select></label><label><span>Inspection angle</span><select id="angle"><option value="">Three-quarter</option><option value="-side">Side (walk)</option></select></label><nav id="clips"')
    s=s.replace('const frames=data.previewFrames','const frames=data.previewFrames\nconst lod=el("lod"),angle=el("angle");let selectedClip="idle"')
    s=s.replace('function choose(clip){','function choose(clip){\n selectedClip=clip; angle.disabled=clip!=="walk"; if(angle.disabled)angle.value=""')
    s=s.replace("next.src='../animation-previews/'+model.value+'-'+clip+'-sheet.webp'","next.src='previews/'+model.value+'-lod'+lod.value+'-'+clip+angle.value+'-sheet.webp'; el('info').textContent='LOD '+lod.value+' · '+data.assets[model.value].lods[Number(lod.value)].triangles+' triangles · 17 joints · native rendered playback'")
    s=s.replace("'../animation-models/'","'models/'")
    s=s.replace('model.onchange=selectModel','model.onchange=selectModel\nlod.onchange=angle.onchange=()=>choose(selectedClip)')
    s=s.replace('</section>','</section><p style="margin:16px 0">In-place animation review; the approved static models and existing game assets are unchanged. Walk ankle targets and floor contact verified at exported keyframes. Apron clearance uses a walk-only deformation shape. Extreme poses, world-speed matching, finger articulation and first-person grips remain pending.</p><a href="../character-pilot/">Compare approved static models</a>',1)
    s=s.replace('__MOTION_DATA__',json.dumps(m,separators=(',',':')).replace('<',r'\u003c'))
    (target/'index.html').write_text(s)
    home=dist/'index.html';page=home.read_text()
    if 'href="character-pilot-rig/"' not in page:
        page=page.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="character-pilot-rig/">Character Motion 11E.3a</a>',1)
    page=page.replace('Character Motion 11E.3</a>','Character Motion 11E.3a</a>')
    assert 'href="character-pilot-rig/"' in page;home.write_text(page)
    static=dist/'character-pilot/index.html';page=static.read_text()
    if 'href="../character-pilot-rig/"' not in page:
        page=page.replace('All asset studios</a>','All asset studios</a><a href="../character-pilot-rig/">Character motion pilot</a>',1)
        static.write_text(page)
if __name__=='__main__':build(sys.argv[1])
