"""Build the static woodland benchmark alongside the existing hosted asset studio."""
from pathlib import Path
import json,sys,shutil,html
root=Path(__file__).resolve().parents[1]
dist=Path(sys.argv[1]);(dist/'forest').mkdir(parents=True,exist_ok=True)
manifest=json.loads((root/'art/trees/manifest.json').read_text())
data={}
for key,v in manifest['trees'].items():
 data[key]={'radius':v['colliderHint']['radius'],'lods':[{'url':'../models/'+Path(l['path']).name,'triangles':l['triangles']} for l in v['lods']]}
 (dist/'models').is_dir() or exit('Build the hosted Tree Studio first.')
vegetation=json.loads((root/'art/vegetation/manifest.json').read_text())['assets']
(dist/'vegetation').mkdir(exist_ok=True);(dist/'vegetation-previews').mkdir(exist_ok=True)
veg={}
for key,v in vegetation.items():
 model=root/v['model']['path'];shutil.copy2(model,dist/'vegetation'/model.name)
 veg[key]=dict(v,model={'url':'../vegetation/'+model.name,'triangles':v['model']['triangles']})
for file in (root/'art/vegetation/previews').glob('*.jpg'):shutil.copy2(file,dist/'vegetation-previews'/file.name)
ground=json.loads((root/'art/terrain/manifest.json').read_text())
for d in ('terrain-models','terrain-textures','terrain-previews','terrain-gallery'):(dist/d).mkdir(exist_ok=True)
terrain_data={'layers':[],'assets':{}}
for layer in ground['layers']:
 src=root/layer['path'];shutil.copy2(src,dist/'terrain-textures'/src.name)
 terrain_data['layers'].append(dict(layer,url='../terrain-textures/'+src.name))
for key,v in ground['assets'].items():
 model=root/v['model']['path'];shutil.copy2(model,dist/'terrain-models'/model.name)
 terrain_data['assets'][key]=dict(v,model={'url':'../terrain-models/'+model.name,'triangles':v['model']['triangles']})
for file in (root/'art/terrain/previews').glob('*.jpg'):shutil.copy2(file,dist/'terrain-previews'/file.name)
template=(root/'tools/forest_benchmark_template.html').read_text()
template=template.replace('__GROUND_DATA__',json.dumps(terrain_data,separators=(',',':'))).replace('__TERRAIN_MODULE__',(root/'tools/terrain_benchmark.js').read_text())
template=template.replace('__WATER_MODULE__',(root/'tools/water_benchmark.js').read_text())
template=template.replace('__FARM_MODULE__',(root/'tools/farm_benchmark.js').read_text())
template=template.replace('__VILLAGE_MODULE__',(root/'tools/village_benchmark.js').read_text()).replace('__FOREST_DATA__',json.dumps(data,separators=(',',':'))).replace('__VEG_DATA__',json.dumps(veg,separators=(',',':')))
(dist/'forest/index.html').write_text(template.replace('__SCENE_DATA__','{"assets":{},"layout":[]}'))
studio=dist/'index.html';s=studio.read_text()
if 'href="forest/"' not in s:
 s=s.replace('<div class="version">Asset pack 01 · v2</div>','<a href="forest/" style="color:#e6eddb;background:#344938;border:1px solid #758771;padding:10px;border-radius:7px;text-decoration:none;font-size:13px">Woodland Test</a>')
 studio.write_text(s)
# Rendered assets remain reviewable without WebGL.
gallery=dist/'vegetation-gallery';gallery.mkdir(exist_ok=True)
tiles=''.join(f'<article><img loading="lazy" src="../vegetation-previews/{html.escape(key)}.jpg" alt="{html.escape(v["label"])} rendered from actual GLB"><div><h2>{html.escape(v["label"])}</h2><p>{v["model"]["triangles"]:,} triangles</p></div></article>' for key,v in vegetation.items())
gallery.joinpath('index.html').write_text("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vegetation Pack 01</title><style>
*{box-sizing:border-box}body{margin:0;background:#18271f;color:#ecf1e2;font:16px system-ui,sans-serif}header,main{max-width:1040px;margin:auto;padding:18px}header{display:flex;justify-content:space-between;flex-wrap:wrap;align-items:center;gap:12px}h1{font:500 clamp(24px,5vw,36px) Georgia;margin:0}a{display:inline-block;color:#e6ecdc;background:#344938;border:1px solid #789273;border-radius:8px;text-decoration:none;padding:11px 14px}main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}article{overflow:hidden;border:1px solid #5d705c;border-radius:10px;background:#26392c}img{width:100%;aspect-ratio:1;object-fit:cover;display:block}article div{padding:10px}h2{font-size:15px;font-weight:600;margin:0}p{font-size:13px;color:#c1d1b9;margin:5px 0 0}@media(min-width:760px){main{grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}} </style><header><div><h1>Forest Floor</h1><p>Vegetation Pack 01 · rendered models</p></div><a href="../forest/">Walk through woodland</a></header><main>"""+tiles+"</main></html>")
studio_text=studio.read_text()
if 'href="vegetation-gallery/"' not in studio_text:
 studio_text=studio_text.replace('<a href="forest/"','<a href="vegetation-gallery/" style="color:#e6eddb;background:#344938;border:1px solid #758771;padding:10px;border-radius:7px;text-decoration:none;font-size:13px">Vegetation</a><a href="forest/"',1)
 studio.write_text(studio_text)
print('Built',dist/'forest/index.html')

# Use the same gallery presentation as the vegetation pack.
surface_tiles=''.join(f'<article><img loading="lazy" src="../terrain-textures/{html.escape(layer["key"])}.jpg" alt="{html.escape(layer["key"])} tiling material"><div><h2>{html.escape(layer["key"].title())}</h2><p>Repeating ground material</p></div></article>' for layer in ground['layers'])
stone_tiles=''.join(f'<article><img loading="lazy" src="../terrain-previews/{html.escape(key)}.jpg" alt="{html.escape(v["label"])} rendered from actual GLB"><div><h2>{html.escape(v["label"])}</h2><p>{v["model"]["triangles"]:,} triangles</p></div></article>' for key,v in ground['assets'].items())
page=gallery.joinpath('index.html').read_text().replace('Vegetation Pack 01','Terrain Pack 01').replace('Forest Floor','Ground &amp; Stone').replace(' · rendered models',' · surfaces and rendered models').replace(tiles,surface_tiles+stone_tiles)
(dist/'terrain-gallery/index.html').write_text(page)
s=studio.read_text()
if 'href="terrain-gallery/"' not in s:
 s=s.replace('<a href="vegetation-gallery/"','<a href="terrain-gallery/" style="color:#e6eddb;background:#344938;border:1px solid #758771;padding:10px;border-radius:7px;text-decoration:none;font-size:13px">Terrain</a><a href="vegetation-gallery/"',1)
if 'class="studio-nav"' not in s:
 s=s.replace('<a href="terrain-gallery/"','<nav class="studio-nav" aria-label="Asset studios"><a href="terrain-gallery/"',1).replace('</a></header>','</a></nav></header>',1)
 s=s.replace('</style>','header{flex-wrap:wrap}.studio-nav{display:flex;flex-wrap:wrap;gap:7px}.studio-nav a{display:inline-flex;align-items:center;min-height:44px}@media(max-width:480px){.studio-nav{width:100%}.studio-nav a{flex:1;justify-content:center}}</style>',1)
studio.write_text(s)


from build_village_benchmark import build_village
build_village(dist,template)
from build_farm_benchmark import build_farm
build_farm(dist,template)
from build_production_benchmark import build_production
build_production(dist,template)

from build_town_benchmark import build_town
build_town(dist,template)

from build_infrastructure_benchmark import build_infrastructure
build_infrastructure(dist,template)

from build_props_benchmark import build_props
build_props(dist,template)

from build_outdoor_benchmark import build_outdoor_benchmark
build_outdoor_benchmark(dist,template)

from build_equipment_benchmark import build_equipment_benchmark
build_equipment_benchmark(dist,template)

from build_construction_benchmark import build_construction_benchmark
build_construction_benchmark(dist,template)

from build_wildlife_benchmark import build_wildlife_benchmark
build_wildlife_benchmark(dist,template)

from animal_benchmark import build_animal_benchmark
build_animal_benchmark(dist,template,'livestock')

from build_character_benchmark import build_character_benchmark
build_character_benchmark(dist,template)

from build_animation_gallery import build_animation_gallery
build_animation_gallery(dist)
