"""Generate a standalone offline WebGL 2 viewer from the source GLBs."""
from pathlib import Path
import base64,json,sys
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'art/trees/manifest.json').read_text())
data={}
for k,v in manifest['trees'].items():
 data[k]={'label':v['label'],'height':v['nominalHeight'],'lods':[]}
 for l in v['lods']:
  data[k]['lods'].append(dict(l,base64=base64.b64encode((root/l['path']).read_bytes()).decode()))
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'tree-studio.html'
out.write_text((root/'tools/tree_preview_template.html').read_text().replace('__ASSET_DATA__',json.dumps(data,separators=(',',':'))))
print(out,out.stat().st_size)
