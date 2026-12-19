"""Infrastructure art benchmark, using the existing shared renderer."""
from pathlib import Path
from html import escape
import json
ROOT=Path(__file__).resolve().parents[1]
def build_infrastructure(dist,template):
 arch=json.loads((ROOT/'art/architecture/manifest.json').read_text())
 for d in ('infrastructure','infrastructure-gallery'):(dist/d).mkdir(exist_ok=True)
 all_assets={**arch['modules'],**arch['buildings']}
 assets={t['asset']:{**all_assets[t['asset']],'model':{'url':'../architecture-models/'+Path(all_assets[t['asset']]['model']['path']).name,'triangles':all_assets[t['asset']]['model']['triangles']}} for t in arch['infrastructureScene']}
 scene={'assets':assets,'layout':arch['infrastructureScene'],'spawnZ':27,'grade':arch['infrastructureGrade'],'water':arch['infrastructureWater'],'gallery':'../infrastructure-gallery/','landmarks':arch['infrastructureLandmarks']}
 page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Village Infrastructure').replace('Forest benchmark · Alpha 03','Infrastructure benchmark · Alpha 09').replace('Walkable woodland test','Walkable fortifications and crossings test').replace('Preparing the woodland','Preparing the infrastructure').replace('../previews/oak-lod0.jpg','../architecture-previews/infrastructure-overview.jpg').replace('Actual oak model used in this test','Infrastructure layout rendered from actual 3D models').replace('It Takes a Village — Woodland Test','It Takes a Village — Village Infrastructure').replace('<button id="reset">Reset position</button>','<label for="landmark" style="margin-top:8px">Test location</label><select id="landmark"><option value="lane">Approach road</option><option value="gate">Gatehouse</option><option value="store">Storage yard</option><option value="timber">Timber bridge</option><option value="stone">Stone bridge</option></select><button id="reset">Reset position</button>')
 (dist/'infrastructure/index.html').write_text(page)
 style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
 def tile(k,v):
  title=escape(v['label']);stations=', '.join(t['kind'].replace('-',' ').capitalize() for t in v.get('stations',[]))
  detail=f'<details><summary>Inspect interior (roof cutaway)</summary><img loading="lazy" src="../architecture-previews/{k}-work-area.jpg" alt="Roof cutaway of the actual {title} model"></details>' if k in ('resource-storage','food-storage') else ''
  features=f'<p>Interior features: {escape(stations)}</p>' if stations else ''
  return f'<article><img loading="lazy" src="../architecture-previews/{k}.jpg" alt="Rendered {title} 3D model"><div><h2>{title}</h2><p>{escape(v["description"])}</p>{features}<p>{v["model"]["triangles"]:,} triangles</p>{detail}<a href="../architecture-models/{k}.glb" download>GLB model</a></div></article>'
 tiles=''.join(tile(k,arch['buildings'][k]) for k in arch['infrastructure'])
 (dist/'infrastructure-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Village Infrastructure Pack — Alpha 09</title><style>'''+style+'''
 section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 24px Georgia;margin:22px 0 8px}main{padding:12px 0 22px}article img{aspect-ratio:740/600;object-fit:contain}article p{font-size:14px;line-height:1.45}article a{font-size:14px;padding:9px;margin-top:12px}.overview{width:100%;aspect-ratio:1400/950;object-fit:contain;border-radius:12px}details{margin-top:12px;color:#dce7c7}summary{cursor:pointer;font-size:14px;padding:8px 0}details img{border-radius:5px}.caption{font-size:14px;margin:8px 0 16px}header nav{display:flex;gap:8px;flex-wrap:wrap}@media(max-width:580px){main{grid-template-columns:1fr}}
 </style><header><div><h1>Village Infrastructure Pack</h1><p>Alpha 09 · Actual 3D asset renders</p></div><nav><a href="../infrastructure/">Explore district</a><a href="../">Asset studio</a></nav></header><section><img class="overview" src="../architecture-previews/infrastructure-overview.jpg" alt="Defensive perimeter and two bridge crossings"><p class="caption">Studio render of the infrastructure models in the riverside test layout. Climbable upper levels and working gate mechanisms are not yet implemented.</p><h2>Storage, crossings and fortifications</h2><main>'''+tiles+'''</main></section></html>''')
 studio=dist/'index.html';s=studio.read_text()
 if 'href="infrastructure/"' not in s:s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="infrastructure-gallery/">Infrastructure Assets</a><a href="infrastructure/">Infrastructure Test</a>',1)
 studio.write_text(s)
