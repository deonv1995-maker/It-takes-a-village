"""Build an isolated pilot inspector using the existing static studio viewer."""
import json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'art/character-pilot'
def build(dist):
    dist=Path(dist);out=dist/'character-pilot';out.mkdir(exist_ok=True)
    models=out/'models';previews=out/'previews';models.mkdir(exist_ok=True);previews.mkdir(exist_ok=True)
    data=json.loads((SRC/'manifest.json').read_text())['assets']
    for k,v in data.items():
        for lod in v['lods']:
            src=ROOT/lod['path'];shutil.copy2(src,models);lod['url']='models/'+src.name;lod['preview']='previews/'+k+('-lod1' if lod['lod']==1 else '')+'.jpg'
        for suffix in ('','-front','-profile','-face','-lod1','-crown-lod0','-crown-lod1'):
            shutil.copy2(SRC/'previews'/f'{k}{suffix}.jpg',previews)
    home=dist/'index.html';page=home.read_text()
    viewer=re.sub(r'<nav class="studio-nav".*?</nav>','<nav class="studio-nav"><a href="../">All asset studios</a></nav>',page,count=1,flags=re.S)
    viewer=viewer.replace('Tree Studio','Character Pilot · 11E.2a').replace('Interactive 3D tree model','Interactive 3D character model').replace('Species','Character').replace('species','character').replace('id="character"','id="species"').replace("getElementById('character')","getElementById('species')").replace("let key='oak'","let key='pilot-man'")
    viewer=re.sub(r'(<script id="asset-data" type="application/json">).*?(</script>)',lambda m:m[1]+json.dumps(data,separators=(',',':'))+m[2],viewer,count=1,flags=re.S)
    viewer=viewer.replace('Original textured 3D models. Original 3D assets with rendered fallback previews. Forest-scale performance has not yet been measured.','Static review only. Female hair crown protected at both detail levels. Male approved. Rigging, first-person arms and phone performance are pending. The stable NPC assets are unchanged.')
    viewer=viewer.replace('<div class="foot">','<div class="label">Rendered inspection angles</div><div class="buttons" id="angles"><button data-angle="">3/4</button><button data-angle="-front">Front</button><button data-angle="-profile">Side</button><button data-angle="-face">Face</button><button data-angle="-crown-lod0" data-view-lod="0">Crown · LOD0</button><button data-angle="-crown-lod1" data-view-lod="1">Crown · LOD1</button></div><a id="download" style="color:#e6eddb" download>Download selected GLB</a><div class="foot">',1)
    viewer=viewer.replace('fallback.src=m.preview;','fallback.src=m.preview;document.getElementById("download").href=m.url;')
    viewer=viewer.replace('select(key,lod);\n</script>','select(key,lod);\n</script>')
    viewer=viewer.replace('</body>', '''<script>document.querySelectorAll('[data-angle]').forEach(b=>b.onclick=()=>{setMode('image');let viewLod=Number(b.dataset.viewLod||0);select(key,viewLod);fallback.src='previews/'+key+b.dataset.angle+'.jpg';status.textContent=DATA[key].label+' · LOD'+viewLod+' rendered view';});</script></body>''')
    (out/'index.html').write_text(viewer)
    page=re.sub(r"Character Pilot 11E\.[^<]+</a>","Character Pilot 11E.2a</a>",page)
    home.write_text(page)
    if 'href="character-pilot/"' not in page:
        home.write_text(page.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="character-pilot/">Character Pilot 11E.2a</a>',1))
    assert 'href="character-pilot/"' in home.read_text()
if __name__=='__main__':build(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'dist')
