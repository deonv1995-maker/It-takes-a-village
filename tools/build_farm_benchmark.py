"""Build a separate farm art benchmark and accessible rendered asset gallery.
The existing woodland and village routes remain intact."""
from pathlib import Path
from html import escape
import json,shutil
ROOT=Path(__file__).resolve().parents[1]
def build_farm(dist,template):
 arch=json.loads((ROOT/'art/architecture/manifest.json').read_text())
 farm=json.loads((ROOT/'art/agriculture/manifest.json').read_text())
 for d in ('farm','farm-gallery','farm-models','farm-previews'):(dist/d).mkdir(exist_ok=True)
 for key,v in farm['assets'].items():
  m=ROOT/v['model']['path'];shutil.copy2(m,dist/'farm-models'/m.name)
 for f in (ROOT/'art/agriculture/previews').glob('*.jpg'):shutil.copy2(f,dist/'farm-previews'/f.name)
 def asset(v,directory):
  return {**v,'model':{'url':'../'+directory+'/'+Path(v['model']['path']).name,'triangles':v['model']['triangles']}}
 scene_assets={t['asset']:asset(arch['buildings'][t['asset']],'architecture-models') for t in arch['farmScene']}
 scene_assets.update({k:asset(v,'farm-models') for k,v in farm['assets'].items()})
 scene={'assets':scene_assets,'layout':arch['farmScene'],'spawnZ':46,'farm':{k:farm[k] for k in ('cellMeters','crops','parcels')}}
 page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground','Farmland Testing Ground').replace('Forest benchmark · Alpha 03','Agricultural benchmark · Alpha 06').replace('Walkable woodland test','Walkable agricultural test').replace('Preparing the woodland','Preparing the farmland').replace('../previews/oak-lod0.jpg','../farm-previews/farm-overview.jpg').replace('Actual oak model used in this test','Rendered farm model layout used in this test').replace('It Takes a Village — Woodland Test','It Takes a Village — Farm Test')
 (dist/'farm/index.html').write_text(page)
 style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
 def tile(k,v,directory,preview):
  dims=f'<p>{v["width"]:g} × {v["depth"]:g} m footprint</p>' if 'width' in v else '<p>2 × 2 m repeating cell</p>'
  desc=f'<p>{escape(v["description"])}</p>' if 'description' in v else ''
  return f'<article><img loading="lazy" src="../{preview}/{escape(k)}.jpg" alt="Actual render of {escape(v["label"])}"><div><h2>{escape(v["label"])}</h2>{desc}{dims}<p>{v["model"]["triangles"]:,} triangles</p><a href="../{directory}/{escape(k)}.glb" download>GLB model</a></div></article>'
 structures=''.join(tile(k,arch['buildings'][k],'architecture-models','architecture-previews') for k in arch['agriculture'])
 crops=''.join(tile(k,v,'farm-models','farm-previews') for k,v in farm['assets'].items())
 (dist/'farm-gallery/index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Farm &amp; Field Pack — Alpha 06</title><style>'''+style+'''
 section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 24px Georgia;margin:24px 0 8px}main{padding:8px 0 18px}article img{aspect-ratio:740/600;object-fit:contain}article p{font-size:14px}article a{font-size:14px;padding:8px;margin-top:10px}.overview{width:100%;aspect-ratio:1600/1000;object-fit:contain;border-radius:12px}.intro{font-size:16px;line-height:1.5;max-width:710px}header nav{display:flex;gap:8px;flex-wrap:wrap}@media(max-width:580px){main{grid-template-columns:1fr}header nav a{font-size:14px}}
 </style><header><div><h1>Farm &amp; Field Pack</h1><p>Alpha 06 · Actual 3D asset renders</p></div><nav><a href="../farm/">Enter farm</a><a href="../architecture-gallery/">Architecture</a></nav></header><section><img class="overview" src="../farm-previews/farm-overview.jpg" alt="Farm structures and agricultural plots arranged at consistent scale"><p class="intro">Seven farm structures and eight reusable field-cell models. Crop rows and plots are independent of the building models; the walkable farm is an art test, not a working farming simulation.</p><h2>Farm buildings</h2><main>'''+structures+'''</main><h2>Field and crop states</h2><main>'''+crops+'''</main></section></html>''')
 studio=dist/'index.html';s=studio.read_text()
 if 'href="farm/"' not in s:s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="farm-gallery/">Farm Assets</a><a href="farm/">Farm Test</a>',1)
 studio.write_text(s)
