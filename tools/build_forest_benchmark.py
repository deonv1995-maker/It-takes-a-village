"""Build a portable static woodland benchmark alongside the existing hosted asset studio."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
dist=Path(sys.argv[1]); (dist/'forest').mkdir(parents=True,exist_ok=True)
manifest=json.loads((root/'art/trees/manifest.json').read_text())
data={}
for key,v in manifest['trees'].items():
 data[key]={'radius':v['colliderHint']['radius'],'lods':[{'url':'../models/'+Path(l['path']).name,'triangles':l['triangles']} for l in v['lods']]}
 (dist/'models').is_dir() or exit('Build the hosted Tree Studio first.')
template=(root/'tools/forest_benchmark_template.html').read_text()
(dist/'forest/index.html').write_text(template.replace('__FOREST_DATA__',json.dumps(data,separators=(',',':'))))
studio=dist/'index.html'
s=studio.read_text()
if 'href="forest/"' not in s:
 s=s.replace('<div class="version">Asset pack 01 · v2</div>','<a href="forest/" style="color:#e6eddb;background:#344938;border:1px solid #758771;padding:10px;border-radius:7px;text-decoration:none;font-size:13px">Woodland Test</a>')
 studio.write_text(s)
print('Built',dist/'forest/index.html')
