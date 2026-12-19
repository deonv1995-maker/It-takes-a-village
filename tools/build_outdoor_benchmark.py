"""Outdoor village art benchmark using the shared renderer and scene contracts."""
from pathlib import Path
from html import escape
import json, shutil
ROOT=Path(__file__).resolve().parents[1]

def build_outdoor_benchmark(dist,template):
    m=json.loads((ROOT/'art/outdoor/manifest.json').read_text())
    arch=json.loads((ROOT/'art/architecture/manifest.json').read_text())['buildings']
    for d in ('outdoors','outdoor-gallery','outdoor-models','outdoor-previews'):
        (dist/d).mkdir(exist_ok=True)
    for key,v in m['assets'].items():
        src=ROOT/v['model']['path'];shutil.copy2(src,dist/'outdoor-models'/src.name)
    for f in (ROOT/'art/outdoor/previews').glob('*.jpg'):
        shutil.copy2(f,dist/'outdoor-previews'/f.name)
    configs={}
    for t in m['scene']:
        k=t['asset'];v=m['assets'].get(k) or arch[k]
        prefix='outdoor-models' if k in m['assets'] else 'architecture-models'
        configs[k]={**v,'model':{'url':'../'+prefix+'/'+Path(v['model']['path']).name,'triangles':v['model']['triangles']}}
    scene={'assets':configs,'layout':m['scene'],'grade':m['grade'],'gallery':'../outdoor-gallery/','landmarks':m['landmarks'],'spawnZ':m['landmarks']['lane']['z']}
    options=''.join(f'<option value="{k}">{v}</option>' for k,v in [('lane','Village lane'),('cottage','Cottage garden'),('merchant','Trading yard'),('woodyard','Woodcutter yard')])
    page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Village Life').replace('Forest benchmark · Alpha 03','Outdoor benchmark · Alpha 10B').replace('Walkable woodland test','Walkable decorated village').replace('Preparing the woodland','Preparing the village').replace('../previews/oak-lod0.jpg','../outdoor-previews/village-overview.jpg').replace('Actual oak model used in this test','Studio render of the decorated yards').replace('It Takes a Village — Woodland Test','It Takes a Village — Village Life').replace('<button id="reset">Reset position</button>',f'<label for="landmark" style="margin-top:8px">Test location</label><select id="landmark">{options}</select><button id="reset">Reset position</button>')
    (dist/'outdoors/index.html').write_text(page)
    style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
    def tile(k,v):
        return f'<article><img loading="lazy" src="../outdoor-previews/{k}.jpg" alt="{escape(v["label"])} rendered from model"><div><h2>{escape(v["label"])}</h2><p>{escape(v["description"])}</p><p>{v["model"]["triangles"]:,} triangles</p><a href="../outdoor-models/{k}.glb" download>GLB model</a></div></article>'
    cats=list(dict.fromkeys(v['category'] for v in m['assets'].values()))
    groups=''.join(f'<h2>{escape(cat)}</h2><main>'+''.join(tile(k,v) for k,v in m['assets'].items() if v['category']==cat)+'</main>' for cat in cats)
    (dist/'outdoor-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Outdoor Village Kit — Alpha 10B</title><style>'''+style+'''
    section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 25px Georgia;margin:22px 0 8px}main{padding:10px 0 24px}article img{aspect-ratio:560/460;object-fit:contain}article p{font-size:14px;line-height:1.45}article a{font-size:14px;padding:9px;margin-top:12px}.overview{border-radius:9px;width:100%;aspect-ratio:1140/900;object-fit:contain}figure{margin:0}.yards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.yard{width:100%;aspect-ratio:5/4;object-fit:contain;border-radius:8px}figcaption{font-size:14px;margin:8px 0 16px}header nav{display:flex;gap:8px;flex-wrap:wrap}@media(max-width:580px){main,.yards{grid-template-columns:1fr}}
    </style><header><div><h1>Outdoor village details</h1><p>Alpha 10B · Standalone GLB models</p></div><nav><a href="../outdoors/">Explore decorated village</a><a href="../">Asset studio</a></nav></header><section><figure><img class="overview" src="../outdoor-previews/village-overview.jpg" alt="Studio render of cottage, trader and woodcutter with authored outdoor props"><figcaption>Cottage garden, merchant yard and woodcutter yard — arranged from actual game models.</figcaption></figure><div class="yards"><figure><img class="yard" src="../outdoor-previews/cottage-yard.jpg" alt="Cottage garden with laundry and trough"><figcaption>Cottage garden</figcaption></figure><figure><img class="yard" src="../outdoor-previews/merchant-yard.jpg" alt="Trader with cart and stored goods"><figcaption>Merchant yard</figcaption></figure><figure><img class="yard" src="../outdoor-previews/woodcutter-yard.jpg" alt="Woodcutter yard with firewood, chopping stump and wheelbarrow"><figcaption>Woodcutter yard</figcaption></figure></div>'''+groups+'''</section></html>''')
    studio=dist/'index.html';s=studio.read_text()
    if 'href="outdoors/"' not in s:
        s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="outdoor-gallery/">Outdoor Assets</a><a href="outdoors/">Village Life</a>',1)
    studio.write_text(s)
