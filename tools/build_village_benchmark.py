"""Build the architecture gallery and village route using the shared forest renderer."""
from pathlib import Path
from html import escape
import json,shutil,math
ROOT=Path(__file__).resolve().parents[1]
def build_village(dist,template):
 architecture=json.loads((ROOT/'art/architecture/manifest.json').read_text())
 for d in ('village','architecture-models','architecture-previews','architecture-gallery','architecture-textures'):(dist/d).mkdir(exist_ok=True)
 arch_assets={**architecture['modules'],**architecture['buildings']}
 for key,v in arch_assets.items():
  model=ROOT/v['model']['path'];shutil.copy2(model,dist/'architecture-models'/model.name)
 for file in (ROOT/'art/architecture/previews').glob('*.jpg'):shutil.copy2(file,dist/'architecture-previews'/file.name)
 for file in (ROOT/'art/architecture/textures').glob('*.jpg'):shutil.copy2(file,dist/'architecture-textures'/file.name)
 scene_assets={}
 for item in architecture['scene']:
  key=item['asset'];v=arch_assets[key];scene_assets[key]={**v,'model':{'url':'../architecture-models/'+Path(v['model']['path']).name,'triangles':v['model']['triangles']}}
 manor=next(t for t in architecture['scene'] if t['asset']=='manor-house')
 def point(u,v,heading):return {'x':manor['x']+math.cos(manor['yaw'])*u+math.sin(manor['yaw'])*v,'z':manor['z']-math.sin(manor['yaw'])*u+math.cos(manor['yaw'])*v,'yaw':heading-manor['yaw']}
 landmarks={'lane':{'z':32,'yaw':0},'manor':point(0,4.2,0),'stairs':point(-4.25,-.35,math.pi/2)}
 village=template.replace('__SCENE_DATA__',json.dumps({'assets':scene_assets,'layout':architecture['scene'],'landmarks':landmarks},separators=(',',':'))).replace('Woodland Testing Ground','Village Testing Ground').replace('Forest benchmark · Alpha 03','Village benchmark · Alpha 05').replace('Walkable woodland test','Walkable village test').replace('Preparing the woodland','Preparing the village').replace('../previews/oak-lod0.jpg','../architecture-previews/cottage.jpg').replace('Actual oak model used in this test','Rendered Hearthside cottage model used in this test').replace('It Takes a Village — Woodland Test','It Takes a Village — Village Test')
 village=village.replace('Village benchmark · Alpha 05','Village benchmark · Alpha 11D.3').replace('<button id="reset">Reset position</button>','<label for="landmark">Test location</label><select id="landmark"><option value="lane">Village lane</option><option value="manor">Manor entrance</option><option value="stairs">Manor staircase</option></select><button id="reset">Reset position</button>')
 (dist/'village/index.html').write_text(village)
 def tile(k,v,building=False):
  desc=f'<p>{escape(v["description"])}</p>' if building else ''
  if building and v.get('residential'):
   desc+=f'<p>{v["width"]:g} × {v["depth"]:g} m · {v["stories"]} storey{"s" if v["stories"]>1 else ""}</p>'
   if (dist/'architecture-previews'/f'{k}-rear.jpg').exists():desc+=f'<details><summary>Rear view</summary><img loading="lazy" src="../architecture-previews/{escape(k)}-rear.jpg" alt="Rear of {escape(v["label"])}"></details>'
   if (dist/'architecture-previews'/f'{k}-work-area.jpg').exists():desc+=f'<details><summary>Inspect stair opening and upper landing</summary><img loading="lazy" src="../architecture-previews/{escape(k)}-work-area.jpg" alt="Cutaway of {escape(v["label"])}"></details>'
  return f'<article class="{"building" if building else "module"}"><img loading="lazy" src="../architecture-previews/{escape(k)}.jpg" alt="{escape(v["label"])} rendered from model"><div><h2>{escape(v["label"])}</h2>{desc}<p>{v["model"]["triangles"]:,} triangles</p><a href="../architecture-models/{escape(k)}.glb" download>GLB model</a></div></article>'
 residential_tiles=''.join(tile(k,v,True) for k,v in architecture['buildings'].items() if v.get('residential'))
 main_tiles=''.join(tile(k,v,True) for k,v in architecture['buildings'].items() if not v.get('residential') and not v.get('agricultural') and not v.get('production') and not v.get('civic') and not v.get('infrastructure'))
 module_tiles=''.join(tile(k,v) for k,v in architecture['modules'].items())
 material_tiles=''.join(f'<article><img loading="lazy" src="../architecture-textures/{escape(k)}.jpg" alt="{escape(k)} texture"><div><h2>{escape(k.title())}</h2></div></article>' for k in architecture['materials'])
 style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
 overview='<img class="overview" src="../architecture-previews/residential-lineup.jpg" alt="The four residential models at consistent scale">' if (dist/'architecture-previews/residential-lineup.jpg').exists() else ''
 page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Village Architecture Pack 02</title><style>'''+style+''' section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 24px Georgia;margin:22px 0 5px}main{padding:12px 0 20px}article a{font-size:13px;padding:7px 8px;margin-top:10px}.building img{aspect-ratio:740/600;object-fit:contain}.buildings{grid-template-columns:1fr}.overview{width:100%;aspect-ratio:1600/650;object-fit:contain;border-radius:12px}@media(min-width:760px){.buildings{grid-template-columns:repeat(3,minmax(0,1fr))}} </style><header><div><h1>Village Architecture</h1><p>Original modular building kit · actual model renders</p></div><nav><a href="../village/">Enter village</a> <a href="../farm-gallery/">Farm assets</a> <a href="../production-gallery/">Production assets</a></nav></header><section>'''+overview+'''<h2 id="residential">Residential collection</h2><main class="buildings">'''+residential_tiles+'''</main><h2>Other buildings</h2><main class="buildings">'''+main_tiles+'''</main><h2>Reusable components</h2><main>'''+module_tiles+'''</main><h2>Materials</h2><main>'''+material_tiles+'''</main></section></html>'''
 (dist/'architecture-gallery/index.html').write_text(page)
 studio=dist/'index.html';s=studio.read_text()
 if 'href="village/"' not in s:
  s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="architecture-gallery/">Architecture</a><a href="village/">Village Test</a>',1)
  s=s.replace('</style>','.studio-nav a{color:#e6eddb;background:#344938;border:1px solid #758771;padding:10px;border-radius:7px;text-decoration:none;font-size:13px}</style>',1)
 studio.write_text(s)
