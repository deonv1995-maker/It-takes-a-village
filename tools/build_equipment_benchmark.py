"""Equipment review yard: shared renderer plus image-first gallery."""
from pathlib import Path
from html import escape
import json,shutil
ROOT=Path(__file__).resolve().parents[1]
def build_equipment_benchmark(dist,template):
    m=json.loads((ROOT/'art/equipment/manifest.json').read_text())
    arch=json.loads((ROOT/'art/architecture/manifest.json').read_text())['buildings']
    for d in ('equipment','equipment-gallery','equipment-models','equipment-previews'):
        (dist/d).mkdir(exist_ok=True)
    for key,v in m['assets'].items():
        src=ROOT/v['model']['path'];shutil.copy2(src,dist/'equipment-models'/src.name)
    for f in (ROOT/'art/equipment/previews').glob('*.jpg'):shutil.copy2(f,dist/'equipment-previews'/f.name)
    configs={}
    for t in m['scene']:
        k=t['asset'];v=m['assets'].get(k) or arch[k]
        prefix='equipment-models' if k in m['assets'] else 'architecture-models'
        configs[k]={**v,'model':{'url':'../'+prefix+'/'+Path(v['model']['path']).name,'triangles':v['model']['triangles']}}
    scene={'assets':configs,'layout':m['scene'],'grade':m['grade'],'gallery':'../equipment-gallery/','landmarks':m['landmarks'],'spawnZ':m['landmarks']['lane']['z']}
    options=''.join(f'<option value="{k}">{v}</option>' for k,v in [('lane','Village lane'),('wood','Woodworking and mining'),('farm','Farming tools'),('workshop','Workshop hand tools'),('fish','Fishing equipment'),('materials','Gathered materials'),('crops','Harvested crops'),('animal','Animal products')])
    page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Equipment Yard').replace('Forest benchmark · Alpha 03','Equipment benchmark · Alpha 10C').replace('Walkable woodland test','Walkable equipment yard').replace('Preparing the woodland','Preparing the equipment yard').replace('../previews/oak-lod0.jpg','../equipment-previews/wood-tools-display.jpg').replace('Actual oak model used in this test','Rendered woodworking and mining models').replace('It Takes a Village — Woodland Test','It Takes a Village — Equipment Yard').replace('<button id="reset">Reset position</button>',f'<label for="landmark" style="margin-top:8px">Test location</label><select id="landmark">{options}</select><button id="reset">Reset position</button>')
    (dist/'equipment/index.html').write_text(page)
    style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
    def tile(k,v):
        grip='<p>Hand-grip and working-point anchors included.</p>' if v['grip'] else ''
        return f'<article><img loading="lazy" src="../equipment-previews/{k}.jpg" alt="{escape(v["label"])} rendered from model"><div><h2>{escape(v["label"])}</h2><p>{escape(v["description"])}</p><p>{v["model"]["triangles"]:,} triangles</p>{grip}<a href="../equipment-models/{k}.glb" download>GLB model</a></div></article>'
    cats=list(dict.fromkeys(v['category'] for v in m['assets'].values()))
    groups=''.join(f'<h2>{escape(cat)}</h2><main>'+''.join(tile(k,v) for k,v in m['assets'].items() if v['category']==cat)+'</main>' for cat in cats)
    displays=''.join(f'<figure><img loading="lazy" src="../equipment-previews/{t["id"]}-display.jpg" alt="{escape(t["label"])} on workbench"><figcaption>{escape(t["label"])}</figcaption></figure>' for t in m['displays'])
    (dist/'equipment-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Equipment &amp; Resources — Alpha 10C</title><style>'''+style+'''
    section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 25px Georgia;margin:22px 0 8px}main{padding:10px 0 24px}article img{aspect-ratio:560/460;object-fit:contain}article p{font-size:14px;line-height:1.45}article a{font-size:14px;padding:9px;margin-top:12px}.displays{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.displays img{width:100%;aspect-ratio:900/660;object-fit:contain;border-radius:8px}figure{margin:0}figcaption{font-size:14px;margin:8px 0 16px}header nav{display:flex;gap:8px;flex-wrap:wrap}@media(max-width:580px){main,.displays{grid-template-columns:1fr}}
    </style><header><div><h1>Tools, equipment &amp; resources</h1><p>Alpha 10C · Standalone GLB models</p></div><nav><a href="../equipment/">Explore equipment yard</a><a href="../">Asset studio</a></nav></header><section><div class="displays">'''+displays+'''</div>'''+groups+'''</section></html>''')
    studio=dist/'index.html';s=studio.read_text()
    if 'href="equipment/"' not in s:
        s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="equipment-gallery/">Equipment Assets</a><a href="equipment/">Equipment Yard</a>',1)
    studio.write_text(s)
