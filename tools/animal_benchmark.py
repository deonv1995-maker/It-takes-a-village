"""Common image-first animal gallery and walkable observation scene builder."""
from pathlib import Path
from html import escape
import json,shutil
ROOT=Path(__file__).resolve().parents[1]

PACKS={
 'wildlife':{'title':'Woodland wildlife','alpha':'11F.1','scene_title':'Wildlife Observation Meadow','short':'Wildlife','environment':'meadow','nav':'Wildlife Meadow','lineup_size':'1440/530','model_counter':'wildlife models','subtitle':'Original animal models, true-scale lineup'},
 'livestock':{'title':'Farm animals','alpha':'11D.4b','scene_title':'Livestock Observation Farm','short':'Livestock','environment':'farm','nav':'Livestock Farm','lineup_size':'1800/620','model_counter':'farm assets','subtitle':'Original domestic animal models, true-scale lineup'},
}

def build_animal_benchmark(dist,template,pack):
    cfg=PACKS[pack];manifest=json.loads((ROOT/f'art/{pack}/manifest.json').read_text())
    gallery=f'{pack}-gallery';models=f'{pack}-models';previews=f'{pack}-previews'
    for d in (pack,gallery,models,previews):(dist/d).mkdir(exist_ok=True)
    animals={}
    for k,v in manifest['assets'].items():
        lods=[]
        for model in v['lods']:
            src=ROOT/model['path'];shutil.copy2(src,dist/models/src.name)
            lods.append({'url':'../'+models+'/'+src.name,'triangles':model['triangles']})
        animals[k]={**v,'lods':lods,'model':lods[0]}
    for f in (ROOT/f'art/{pack}/previews').glob('*.jpg'):shutil.copy2(f,dist/previews/f.name)
    assets=dict(animals)
    arch=json.loads((ROOT/'art/architecture/manifest.json').read_text())['buildings']
    for building in sorted({t['asset'] for t in manifest['layout']}-set(animals)):
        v=arch[building];model=v['model'];filename=Path(model['path']).name
        # The architecture gallery builder has already copied these shared structures.
        assert (dist/'architecture-models'/filename).is_file()
        assets[building]={**v,'model':{'url':'../architecture-models/'+filename,'triangles':model['triangles']}}
    scene={'assets':assets,'gallery':'../'+gallery+'/','layout':manifest['layout'],'grade':manifest['grade'],'landmarks':manifest['landmarks'],'spawnZ':manifest['spawnZ'],'lodDistance':manifest['lodDistance']}
    options=''.join(f'<option value="{escape(k)}">{escape(v["label"])}</option>' for k,v in manifest['landmarks'].items())
    page=(template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':')))
          .replace('Woodland Testing Ground',cfg['scene_title'])
          .replace('Forest benchmark · Alpha 03',cfg['short']+' benchmark · Alpha '+cfg['alpha'])
          .replace('Walkable woodland test',cfg['scene_title'])
          .replace('Preparing the woodland','Preparing the '+cfg['environment'])
          .replace('../previews/oak-lod0.jpg',f'../{previews}/lineup.jpg')
          .replace('Actual oak model used in this test',f'Actual {pack} model lineup')
          .replace('It Takes a Village — Woodland Test','It Takes a Village — '+cfg['short'])
          .replace("+' village assets<br>'","+' "+cfg['model_counter']+"<br>'")
          .replace('<button id="reset">Reset position</button>',f'<label for="landmark" style="margin-top:8px">Observe animals</label><select id="landmark">{options}</select><button id="reset">Reset position</button>')
          .replace('>Tree Studio</a>','>Asset Studio</a>'))
    (dist/pack/'index.html').write_text(page)
    style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
    def tile(k,v):
        high,low=v['lods'];reduction=round((1-low['triangles']/high['triangles'])*100)
        refinement='<p>Continuous body mesh</p>' if v.get('anatomyPass') else '<p>Refined surface · 11D.4a</p>' if v.get('surfacePass') else ''
        housing=f'<p>Housing: <a class="housing" href="../farm-gallery/">{escape(arch[v["housing"]]["label"])}</a></p>' if 'housing' in v else ''
        return f'''<article><img loading="lazy" class="animal-image" src="../{previews}/{k}.jpg" alt="{escape(v['label'])}, actual model in three-quarter view"><div class="detail"><h2>{escape(v['label'])}</h2><p>{escape(v['description'])}</p><p>{v['height']:.2f} m tall · LOD0 {high['triangles']:,} tris · LOD1 {low['triangles']:,} tris ({reduction}% fewer)</p>{refinement}{housing}<details><summary>Side profile</summary><img loading="lazy" class="profile" src="../{previews}/{k}-profile.jpg" alt="{escape(v['label'])} side profile"></details><nav><a href="{high['url']}" download>Detailed GLB</a><a href="{low['url']}" download>Low-detail GLB</a></nav></div></article>'''
    markup=''.join(tile(k,v) for k,v in animals.items())
    css='''
    header p{font-size:14px}header nav,article nav{display:flex;gap:8px;flex-wrap:wrap}section{max-width:1040px;margin:auto;padding:0 18px}.lineup{border:1px solid #5d705c;border-radius:12px;overflow:hidden;margin:0 0 14px;background:#26392c}.lineup img{aspect-ratio:LINEUP;object-fit:contain;background:#83947c}.lineup figcaption{padding:12px 14px;font-size:14px;color:#c1d1b9}main{padding:0 0 22px;align-items:start;grid-template-columns:repeat(2,minmax(0,1fr))}article img{aspect-ratio:800/620;object-fit:contain;background:#83947c}article .detail{padding:14px}article h2{font:500 22px Georgia}article p{font-size:16px;line-height:1.45;margin:8px 0}details{margin:14px 0}summary{cursor:pointer;font-size:15px;padding:9px 0;min-height:44px;color:#e6eddb}article nav a{font-size:14px;min-height:44px}header a{min-height:44px}.housing{display:inline;background:none;border:0;padding:0;text-decoration:underline;color:#c9deaf}@media(max-width:640px){main{grid-template-columns:1fr}.lineup img{aspect-ratio:auto}}
    '''.replace('LINEUP',cfg['lineup_size'])
    html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(cfg['title'])} — Alpha {cfg['alpha']}</title><style>{style}{css}</style><header><div><h1>{escape(cfg['title'])}</h1><p>Alpha {cfg['alpha']} · {escape(cfg['subtitle'])}</p></div><nav><a href="../{pack}/">Explore the {cfg['environment']}</a><a href="../">Asset studio</a></nav></header><section><figure class="lineup"><img src="../{previews}/lineup.jpg" alt="All {len(animals)} {pack} models at their relative authored scale"><figcaption>Actual models shown at the same scale. Two detail levels per animal. Static review models. {sum(bool(v.get('anatomyPass')) for v in animals.values())} animals have a continuous body mesh; eyes, ears and other detail remain separate where appropriate.</figcaption></figure><main>{markup}</main></section></html>'''
    (dist/gallery/'index.html').write_text(html)
    studio=dist/'index.html';s=studio.read_text()
    if f'href="{gallery}/"' not in s:
        s=s.replace('<nav class="studio-nav" aria-label="Asset studios">',f'<nav class="studio-nav" aria-label="Asset studios"><a href="{gallery}/">{cfg["short"]} Assets</a><a href="{pack}/">{cfg["nav"]}</a>',1)
    studio.write_text(s)
