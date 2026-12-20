"""Publish the anatomical first-person rig inspector without altering other studios."""
import json,shutil,sys
from pathlib import Path
from PIL import Image
from build_pilot_hands import ROOT,OUT
def build(dist):
    dist=Path(dist);target=dist/'character-pilot-hands';m=json.loads((OUT/'manifest.json').read_text())
    for folder in ('models','previews'):(target/folder).mkdir(parents=True,exist_ok=True)
    for key,item in m['assets'].items():
        shutil.copy2(ROOT/item['lods'][0]['path'],target/'models')
        for clip in item['clips']:
            name=f'{key}-{clip}-sheet.webp'
            shutil.copy2(OUT/'previews'/name,target/'previews')
        for phase in ([0] if item['tool'] else [0,6]):
            name=f'{key}-detail-{phase}.webp'
            shutil.copy2(OUT/'previews'/name,target/'previews')
    s=(ROOT/'tools/animation_gallery.html').read_text()
    s=s.replace('Motion studies · It Takes a Village','First-person hands · It Takes a Village').replace('It Takes a Village · 11D.2','It Takes a Village · 11E.4').replace('<h1>Motion studies</h1>','<h1>First-person hands</h1>')
    s=s.replace('First-person tools','Approved character hands').replace("const labels={","const labels={grip:'Open / close',")
    s=s.replace('<a id="near" download>Near GLB</a><a id="far" download>Distant GLB</a>','<a id="near" download>Download rigged GLB</a>')
    s=s.replace("next.src='../animation-previews/'","next.src='previews/'")
    s=s.replace("for(const [i,id] of ['near','far'].entries())el(id).href='../animation-models/'+item.lods[i].path.split('/').pop()","el('near').href='models/'+item.lods[0].path.split('/').pop(); const details=el('details');details.replaceChildren();for(const phase of item.tool?[0]:[0,6]){const a=document.createElement('a'),img=document.createElement('img');a.href='previews/'+model.value+'-detail-'+phase+'.webp';a.target='_blank';img.src=a.href;img.alt=item.tool?'Palm-side equipment grip':phase?'Closed hand':'Open hand';a.append(img);details.append(a)}")
    s=s.replace("const context=item.tool?(item.side==='left'?'Left hand':'Right hand')+' · '+(item.tool==='unlit-torch'?'Unlit torch':'Tool grip'):'In-place motion'","const context=(item.side==='L'?'Left hand':'Right hand')+' · '+item.lods[0].triangles+' arm triangles'")
    s=s.replace('</section>','</section><h2 style="font:normal 1.3rem Georgia,serif;margin:24px 0 10px">Palm-side inspection</h2><div id="details" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px"></div><p style="margin:16px 0">Anatomical hand meshes, matching character skin and sleeves, and articulated finger rig. Equipment examples are grip studies; precise contact, tool actions, two-hand IK and mobile runtime integration are pending.</p><a href="../character-pilot-rig/">Character motion pilot</a>',1)
    s=s.replace('</style>','#details img{display:block;width:100%;border-radius:10px;border:1px solid var(--line)}</style>',1)
    s=s.replace('__MOTION_DATA__',json.dumps(m,separators=(',',':')).replace('<',r'\u003c'))
    (target/'index.html').write_text(s)
    home=dist/'index.html';page=home.read_text()
    if 'href="character-pilot-hands/"' not in page:page=page.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="character-pilot-hands/">First-person Hands 11E.4</a>',1)
    assert 'href="character-pilot-hands/"' in page;home.write_text(page)
    rig=dist/'character-pilot-rig/index.html';page=rig.read_text()
    if 'href="../character-pilot-hands/"' not in page:page=page.replace('Compare approved static models</a>','Compare approved static models</a><p style="margin:12px 0"><a href="../character-pilot-hands/">First-person hand pilot</a></p>')
    rig.write_text(page)
if __name__=='__main__':build(sys.argv[1])
