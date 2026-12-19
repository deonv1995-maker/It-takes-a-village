"""Production and waterside art benchmark, using the existing shared renderer."""
from pathlib import Path
from html import escape
import json
ROOT=Path(__file__).resolve().parents[1]
def build_production(dist,template):
 arch=json.loads((ROOT/'art/architecture/manifest.json').read_text())
 for d in ('production','production-gallery'):(dist/d).mkdir(exist_ok=True)
 assets={t['asset']:{**arch['buildings'][t['asset']],'model':{'url':'../architecture-models/'+Path(arch['buildings'][t['asset']]['model']['path']).name,'triangles':arch['buildings'][t['asset']]['model']['triangles']}} for t in arch['productionScene']}
 scene={'assets':assets,'layout':arch['productionScene'],'spawnZ':34,'water':arch['productionWater'],'landmarks':{'lane':{'z':34,'yaw':0},'dock':{'x':34.2,'z':19,'yaw':1.57079632679}}}
 page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Workshop &amp; River District').replace('Forest benchmark · Alpha 03','Production benchmark · Alpha 07').replace('Walkable woodland test','Walkable production and river test').replace('Preparing the woodland','Preparing the workshops').replace('../previews/oak-lod0.jpg','../architecture-previews/riverside-overview.jpg').replace('Actual oak model used in this test','Illustrative riverside render from the actual 3D models').replace('It Takes a Village — Woodland Test','It Takes a Village — Production Test').replace('<button id="reset">Reset position</button>','<label for="landmark" style="margin-top:8px">Test location</label><select id="landmark"><option value="lane">Workshop lane</option><option value="dock">Fishing dock</option></select><button id="reset">Reset position</button>')
 (dist/'production/index.html').write_text(page)
 style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
 def tile(k,v):
  title=escape(v['label']);stations=', '.join(t['kind'].replace('-',' ').capitalize() for t in v['stations'])
  detail=f'<details><summary>Inspect work area (roof cutaway)</summary><img loading="lazy" src="../architecture-previews/{k}-work-area.jpg" alt="Roof cutaway of the actual {title} model"></details>' if k!='fishing-dock' else ''
  return f'<article><img loading="lazy" src="../architecture-previews/{k}.jpg" alt="Rendered {title} 3D model"><div><h2>{title}</h2><p>{escape(v["description"])}</p><p>Work areas: {escape(stations)}</p><p>{v["model"]["triangles"]:,} triangles</p>{detail}<a href="../architecture-models/{k}.glb" download>GLB model</a></div></article>'
 tiles=''.join(tile(k,arch['buildings'][k]) for k in arch['production'])
 (dist/'production-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Production &amp; River Pack — Alpha 07</title><style>'''+style+'''
 section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 24px Georgia;margin:22px 0 8px}main{padding:12px 0 22px}article img{aspect-ratio:740/600;object-fit:contain}article p{font-size:14px;line-height:1.45}article a{font-size:14px;padding:9px;margin-top:12px}.overview{width:100%;aspect-ratio:1280/830;object-fit:contain;border-radius:12px}details{margin-top:12px;color:#dce7c7}summary{cursor:pointer;font-size:14px;padding:8px 0}details img{border-radius:5px}.caption{font-size:14px;margin:8px 0 16px}header nav{display:flex;gap:8px;flex-wrap:wrap}@media(max-width:580px){main{grid-template-columns:1fr}}
 </style><header><div><h1>Production &amp; River Pack</h1><p>Alpha 07 · Actual 3D asset renders</p></div><nav><a href="../production/">Explore district</a><a href="../">Asset studio</a></nav></header><section><img class="overview" src="../architecture-previews/riverside-overview.jpg" alt="Illustrative riverside scene using the actual hut and dock models"><p class="caption">Riverside studio render using the shared original assets. The interactive district has a lightweight animated-water test.</p><h2>Workshops &amp; dock</h2><main>'''+tiles+'''</main></section></html>''')
 studio=dist/'index.html';s=studio.read_text()
 if 'href="production/"' not in s:s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="production-gallery/">Production Assets</a><a href="production/">Production Test</a>',1)
 studio.write_text(s)
