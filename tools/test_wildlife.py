"""Validate authored model contracts, actual binary metadata and gallery links."""
import hashlib,json,struct,sys
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
M=json.loads((ROOT/'art/wildlife/manifest.json').read_text())
def check_model(spec,model):
    file=ROOT/model['path'];b=file.read_bytes()
    assert hashlib.sha256(b).hexdigest()==model['sha256'] and len(b)==model['bytes']
    magic,version,length,jsize,jtype=struct.unpack_from('<4sIII4s',b)
    assert (magic,version,length,jtype)==(b'glTF',2,len(b),b'JSON')
    doc=json.loads(b[20:20+jsize]);prims=doc['meshes'][0]['primitives']
    assert len(prims)==len(doc['materials'])==len(doc['images'])==1
    p=prims[0];a=doc['accessors'][p['attributes']['POSITION']]
    assert abs(a['min'][1])<1e-5 and a['max'][1]>.25
    assert a['count']==model['vertices'] and doc['accessors'][p['indices']]['count']==model['triangles']*3
    assert doc['accessors'][p['indices']]['componentType']==5123 and p['mode']==4
    assert 'skins' not in doc and 'animations' not in doc
    assert all(abs(x-y)<.07 for x,y in zip(a['max'],spec['bounds']['max']))
    assert all(abs(x-y)<.07 for x,y in zip(a['min'],spec['bounds']['min']))
class Links(HTMLParser):
    def __init__(self):super().__init__();self.img=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='img':self.img.append(d['src'])
        if tag=='a':self.links.append(d['href'])
for k,v in M['assets'].items():
    assert len(v['lods'])==2 and v['model']==v['lods'][0]
    assert v['lods'][1]['triangles']<v['model']['triangles']*.72
    assert v['height']>0 and v['kind']=='wildlife'
    assert {'nose','head','spine','tail','front.L.root','front.R.root','hind.L.root','hind.R.root'}<=v['anchors'].keys()
    for lod in v['lods']:check_model(v,lod)
    for name in (k,k+'-profile'):
        with Image.open(ROOT/'art/wildlife/previews'/f'{name}.jpg') as im:assert im.size==(800,620);im.verify()
assert set(M['assets'])=={t['asset'] for t in M['layout']}
assert len({t['id'] for t in M['layout']})==len(M['layout'])
dist=Path(sys.argv[1]) if len(sys.argv)>1 else Path('dist')
gallery=dist/'wildlife-gallery';parser=Links();parser.feed((gallery/'index.html').read_text())
assert len(parser.img)==2*len(M['assets'])+1
assert len([u for u in parser.links if u.endswith('.glb')])==2*len(M['assets'])
for url in parser.img+parser.links:
    path=gallery/url
    assert (path/'index.html').is_file() if path.is_dir() else path.is_file(),url
for key,v in M['assets'].items():
    for lod in v['lods']:
        target=dist/'wildlife-models'/Path(lod['path']).name
        assert target.read_bytes()==(ROOT/lod['path']).read_bytes()
print(f"PASS: {len(M['assets'])} wildlife variants, {2*len(M['assets'])} validated GLBs, {len(parser.img)} image links, all downloads")
