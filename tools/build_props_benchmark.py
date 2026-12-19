"""Furnished-house art test: reuse the shared world renderer and original houses."""
from pathlib import Path
from html import escape
import json,shutil
ROOT=Path(__file__).resolve().parents[1]
def build_props(dist,template):
 m=json.loads((ROOT/'art/props/manifest.json').read_text())
 a=json.loads((ROOT/'art/architecture/manifest.json').read_text())
 for d in ('interiors','interior-gallery','prop-models','prop-previews'):(dist/d).mkdir(exist_ok=True)
 for k,v in m['assets'].items():
  src=ROOT/v['model']['path'];shutil.copy2(src,dist/'prop-models'/src.name)
 for f in (ROOT/'art/props/previews').glob('*.jpg'):shutil.copy2(f,dist/'prop-previews'/f.name)
 configs={}
 for t in m['scene']:
  k=t['asset'];v=m['assets'].get(k) or a['buildings'][k];prefix='prop-models' if k in m['assets'] else 'architecture-models'
  configs[k]={**v,'model':{'url':'../'+prefix+'/'+Path(v['model']['path']).name,'triangles':v['model']['triangles']}}
 scene={'assets':configs,'layout':m['scene'],'grade':m['grade'],'gallery':'../interior-gallery/','landmarks':m['landmarks'],'spawnZ':m['landmarks']['lane']['z']}
 options='<option value="lane">Village lane</option><option value="cottage">Single cottage</option><option value="family">Family home</option><option value="yard">Cooking hearth</option>'
 page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Furnished Homes').replace('Forest benchmark · Alpha 03','Interior benchmark · Alpha 10A').replace('Walkable woodland test','Walkable furnished homes').replace('Preparing the woodland','Preparing the interiors').replace('../previews/oak-lod0.jpg','../prop-previews/family-interior.jpg').replace('Actual oak model used in this test','Cutaway of the furnished family home').replace('It Takes a Village — Woodland Test','It Takes a Village — Furnished Homes').replace('<button id="reset">Reset position</button>',f'<label for="landmark" style="margin-top:8px">Test location</label><select id="landmark">{options}</select><button id="reset">Reset position</button>')
 (dist/'interiors/index.html').write_text(page)
 style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
 def tile(k,v):
  return f'<article><img loading="lazy" src="../prop-previews/{k}.jpg" alt="{escape(v["label"])} rendered from model"><div><h2>{escape(v["label"])}</h2><p>{escape(v["description"])}</p><p>{v["width"]:g} × {v["depth"]:g} m · {v["model"]["triangles"]:,} triangles</p><a href="../prop-models/{k}.glb" download>GLB model</a></div></article>'
 cats=list(dict.fromkeys(v['category'] for v in m['assets'].values()))
 groups=''.join(f'<h2>{escape(cat)}</h2><main>'+''.join(tile(k,v) for k,v in m['assets'].items() if v['category']==cat)+'</main>' for cat in cats)
 (dist/'interior-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Interior Asset Kit — Alpha 10A</title><style>'''+style+'''
 section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 25px Georgia;margin:22px 0 8px}main{padding:10px 0 24px}article img{aspect-ratio:560/460;object-fit:contain}article p{font-size:14px;line-height:1.45}article a{font-size:14px;padding:9px;margin-top:12px}.room{border-radius:9px;width:100%;aspect-ratio:1024/800;object-fit:contain}figure{margin:0}figcaption{font-size:14px;margin:8px 0 16px}.rooms{display:grid;grid-template-columns:1fr 1fr;gap:12px}header nav{display:flex;gap:8px;flex-wrap:wrap}@media(max-width:580px){main,.rooms{grid-template-columns:1fr}}
 </style><header><div><h1>Furniture &amp; interiors</h1><p>Alpha 10A · Standalone GLB models</p></div><nav><a href="../interiors/">Explore furnished homes</a><a href="../">Asset studio</a></nav></header><section><div class="rooms"><figure><img class="room" src="../prop-previews/cottage-interior.jpg" alt="Roof cutaway of existing cottage furnished with independent props"><figcaption>Single cottage</figcaption></figure><figure><img class="room" src="../prop-previews/family-interior.jpg" alt="Roof cutaway of the family home with independent props"><figcaption>Family home</figcaption></figure></div>'''+groups+'''</section></html>''')
 studio=dist/'index.html';s=studio.read_text()
 if 'href="interiors/"' not in s:s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="interior-gallery/">Interior Assets</a><a href="interiors/">Furnished Homes</a>',1)
 studio.write_text(s)
