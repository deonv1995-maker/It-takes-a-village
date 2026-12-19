"""Wildlife observation meadow and mobile image-first model gallery."""
from pathlib import Path
from html import escape
import json,shutil
ROOT=Path(__file__).resolve().parents[1]
def build_wildlife_benchmark(dist,template):
    manifest=json.loads((ROOT/'art/wildlife/manifest.json').read_text())
    for d in ('wildlife','wildlife-gallery','wildlife-models','wildlife-previews'):(dist/d).mkdir(exist_ok=True)
    assets={}
    for k,v in manifest['assets'].items():
        lods=[]
        for model in v['lods']:
            src=ROOT/model['path'];shutil.copy2(src,dist/'wildlife-models'/src.name)
            lods.append({'url':'../wildlife-models/'+src.name,'triangles':model['triangles']})
        assets[k]={**v,'lods':lods,'model':lods[0]}
    for f in (ROOT/'art/wildlife/previews').glob('*.jpg'):shutil.copy2(f,dist/'wildlife-previews'/f.name)
    scene={'assets':assets,'gallery':'../wildlife-gallery/','layout':manifest['layout'],'grade':manifest['grade'],'landmarks':manifest['landmarks'],'spawnZ':manifest['spawnZ'],'lodDistance':manifest['lodDistance']}
    options=''.join(f'<option value="{escape(k)}">{escape(v["label"])}</option>' for k,v in manifest['landmarks'].items())
    page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Wildlife Observation Meadow').replace('Forest benchmark · Alpha 03','Wildlife benchmark · Alpha 11A').replace('Walkable woodland test','Wildlife observation meadow').replace('Preparing the woodland','Preparing the meadow').replace('../previews/oak-lod0.jpg','../wildlife-previews/lineup.jpg').replace('Actual oak model used in this test','Actual wildlife model lineup').replace('It Takes a Village — Woodland Test','It Takes a Village — Wildlife').replace("+' village assets<br>'","+' wildlife models<br>'").replace('<button id="reset">Reset position</button>',f'<label for="landmark" style="margin-top:8px">Observe animals</label><select id="landmark">{options}</select><button id="reset">Reset position</button>').replace('>Tree Studio</a>','>Asset Studio</a>')
    (dist/'wildlife/index.html').write_text(page)
    style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
    def tile(k,v):
        high,low=v['lods'];reduction=round((1-low['triangles']/high['triangles'])*100)
        return f'''<article><img loading="lazy" class="animal-image" src="../wildlife-previews/{k}.jpg" alt="{escape(v['label'])}, actual model in three-quarter view"><div class="detail"><h2>{escape(v['label'])}</h2><p>{escape(v['description'])}</p><p>{v['height']:.2f} m tall · LOD0 {high['triangles']:,} tris · LOD1 {low['triangles']:,} tris ({reduction}% fewer)</p><details><summary>Side profile</summary><img loading="lazy" class="profile" src="../wildlife-previews/{k}-profile.jpg" alt="{escape(v['label'])} side profile"></details><nav><a href="{high['url']}" download>Detailed GLB</a><a href="{low['url']}" download>Low-detail GLB</a></nav></div></article>'''
    markup=''.join(tile(k,v) for k,v in assets.items())
    (dist/'wildlife-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Woodland Wildlife — Alpha 11A</title><style>'''+style+'''
    header p{font-size:14px}header nav,article nav{display:flex;gap:8px;flex-wrap:wrap}section{max-width:1040px;margin:auto;padding:0 18px}.lineup{border:1px solid #5d705c;border-radius:12px;overflow:hidden;margin:0 0 14px;background:#26392c}.lineup img{aspect-ratio:1440/530;object-fit:contain;background:#83947c}.lineup figcaption{padding:12px 14px;font-size:14px;color:#c1d1b9}main{padding:0 0 22px;align-items:start;grid-template-columns:repeat(2,minmax(0,1fr))}article img{aspect-ratio:800/620;object-fit:contain;background:#83947c}article .detail{padding:14px}article h2{font:500 22px Georgia}article p{font-size:15px;line-height:1.45;margin:8px 0}details{margin:14px 0}summary{cursor:pointer;font-size:15px;padding:9px 0;min-height:44px;color:#e6eddb}article nav a{font-size:14px;min-height:44px}header a{min-height:44px}@media(max-width:640px){main{grid-template-columns:1fr}.lineup img{aspect-ratio:auto}}
    </style><header><div><h1>Woodland wildlife</h1><p>Alpha 11A · Original animal models, true-scale lineup</p></div><nav><a href="../wildlife/">Explore the meadow</a><a href="../">Asset studio</a></nav></header><section><figure class="lineup"><img src="../wildlife-previews/lineup.jpg" alt="All eight wildlife models at their relative authored scale"><figcaption>Actual models shown at the same scale. Two detail levels per animal. Static art poses; animation follows in Alpha 11D.</figcaption></figure><main>'''+markup+'''</main></section></html>''')
    studio=dist/'index.html';s=studio.read_text()
    if 'href="wildlife-gallery/"' not in s:
        s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="wildlife-gallery/">Wildlife Assets</a><a href="wildlife/">Wildlife Meadow</a>',1)
    studio.write_text(s)
