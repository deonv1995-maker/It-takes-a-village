"""Create the offline preview or a static hosted site from the canonical model manifest."""
from pathlib import Path
import base64,json,argparse,shutil
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('output',nargs='?',default=str(root/'tree-studio.html'));parser.add_argument('--hosting',action='store_true');args=parser.parse_args()
manifest=json.loads((root/'art/trees/manifest.json').read_text())
data={};out=Path(args.output)
if args.hosting:
 out.mkdir(parents=True,exist_ok=True);(out/'models').mkdir(exist_ok=True);(out/'previews').mkdir(exist_ok=True)
for k,v in manifest['trees'].items():
 data[k]={'label':v['label'],'height':v['nominalHeight'],'lods':[]}
 for i,l in enumerate(v['lods']):
  key=f'{k}-lod{i}';model=root/l['path'];render=root/f'art/trees/previews/{key}.jpg'
  if args.hosting:
   model_dest=out/'models'/model.name;render_dest=out/'previews'/render.name
   shutil.copy2(model,model_dest);shutil.copy2(render,render_dest)
   asset=dict(l,url=f'models/{model.name}',preview=f'previews/{render.name}')
  else:asset=dict(l,base64=base64.b64encode(model.read_bytes()).decode(),preview='data:image/jpeg;base64,'+base64.b64encode(render.read_bytes()).decode())
  data[k]['lods'].append(asset)
if args.hosting:out=out/'index.html'
out.write_text((root/'tools/tree_preview_template.html').read_text().replace('__ASSET_DATA__',json.dumps(data,separators=(',',':'))))
print(out,out.stat().st_size)
