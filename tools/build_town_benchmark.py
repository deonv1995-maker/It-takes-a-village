"""Civic and commercial art benchmark, using the existing shared renderer."""
from pathlib import Path
from html import escape
import json,math
ROOT=Path(__file__).resolve().parents[1]
def build_town(dist,template):
 arch=json.loads((ROOT/'art/architecture/manifest.json').read_text())
 for d in ('town','town-gallery'):(dist/d).mkdir(exist_ok=True)
 all_assets={**arch['modules'],**arch['buildings']}
 assets={t['asset']:{**all_assets[t['asset']],'model':{'url':'../architecture-models/'+Path(all_assets[t['asset']]['model']['path']).name,'triangles':all_assets[t['asset']]['model']['triangles']}} for t in arch['civicScene']}
 scene={'assets':assets,'layout':arch['civicScene'],'spawnZ':26,'grade':arch['civicGrade'],'gallery':'../town-gallery/','landmarks':{'lane':{'z':26,'yaw':0},'square':{'x':0,'z':4,'yaw':0},'hall':{'x':-7,'z':-13,'yaw':0},'chapel':{'x':8,'z':-13,'yaw':0}}}
 # Direct review positions are derived from the actual district placement.
 for key,asset in [('hall-rear','village-hall'),('chapel-rear','chapel')]:
  t=next(t for t in arch['civicScene'] if t['asset']==asset);z=-3.15
  scene['landmarks'][key]={'x':t['x']+math.sin(t['yaw'])*z,'z':t['z']+math.cos(t['yaw'])*z,'yaw':math.pi-t['yaw']}
 page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Village Centre').replace('Forest benchmark · Alpha 03','Civic benchmark · Alpha 11D.3.1').replace('Walkable woodland test','Walkable village-centre test').replace('Preparing the woodland','Preparing the village centre').replace('../previews/oak-lod0.jpg','../architecture-previews/town-overview.jpg').replace('Actual oak model used in this test','Village centre rendered from the actual 3D models').replace('It Takes a Village — Woodland Test','It Takes a Village — Village Centre').replace('<button id="reset">Reset position</button>','<label for="landmark" style="margin-top:8px">Test location</label><select id="landmark"><option value="lane">Approach road</option><option value="square">Central square</option><option value="hall">Meeting hall</option><option value="chapel">Chapel</option><option value="hall-rear">Behind council table</option><option value="chapel-rear">Behind chapel altar</option></select><button id="reset">Reset position</button>')
 (dist/'town/index.html').write_text(page)
 style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
 def tile(k,v):
  title=escape(v['label']);stations=', '.join(t['kind'].replace('-',' ').capitalize() for t in v.get('stations',[]))
  detail=f'<details><summary>Inspect interior (roof cutaway)</summary><img loading="lazy" src="../architecture-previews/{k}-work-area.jpg" alt="Roof cutaway of the actual {title} model"></details>' if k!='civic-square' else ''
  features=f'<p>Interior features: {escape(stations)}</p>' if stations else ''
  return f'<article><img loading="lazy" src="../architecture-previews/{k}.jpg" alt="Rendered {title} 3D model"><div><h2>{title}</h2><p>{escape(v["description"])}</p>{features}<p>{v["model"]["triangles"]:,} triangles</p>{detail}<a href="../architecture-models/{k}.glb" download>GLB model</a></div></article>'
 tiles=''.join(tile(k,arch['buildings'][k]) for k in arch['civic'])
 (dist/'town-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Village Centre Pack — Alpha 11D.3.1</title><style>'''+style+'''
 section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 24px Georgia;margin:22px 0 8px}main{padding:12px 0 22px}article img{aspect-ratio:740/600;object-fit:contain}article p{font-size:14px;line-height:1.45}article a{font-size:14px;padding:9px;margin-top:12px}.overview{width:100%;aspect-ratio:1400/950;object-fit:contain;border-radius:12px}details{margin-top:12px;color:#dce7c7}summary{cursor:pointer;font-size:14px;padding:8px 0}details img{border-radius:5px}.caption{font-size:14px;margin:8px 0 16px}header nav{display:flex;gap:8px;flex-wrap:wrap}@media(max-width:580px){main{grid-template-columns:1fr}}
 </style><header><div><h1>Village Centre Pack</h1><p>Alpha 11D.3.1 · Actual 3D asset renders</p></div><nav><a href="../town/">Explore district</a><a href="../">Asset studio</a></nav></header><section><img class="overview" src="../architecture-previews/town-overview.jpg" alt="Central square with all six actual civic buildings"><p class="caption">A studio render of the shared models in their town-square layout. Explore the buildings in the interactive preview.</p><h2>Civic and commercial buildings</h2><main>'''+tiles+'''</main></section></html>''')
 studio=dist/'index.html';s=studio.read_text()
 if 'href="town/"' not in s:s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="town-gallery/">Town Assets</a><a href="town/">Town Test</a>',1)
 studio.write_text(s)
