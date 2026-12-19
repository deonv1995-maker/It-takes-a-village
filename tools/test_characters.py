"""Character assets, model bounds, authored anchors, static gallery & downloads."""
import json,sys,hashlib,struct
from pathlib import Path
from PIL import Image
from test_animal_pack import check_model,Links,ROOT
out=ROOT/'art/characters';m=json.loads((out/'manifest.json').read_text())
dist=Path(sys.argv[1]);all_assets={**m['assets'],**m['hands']}
assert len(m['assets'])==12 and len(m['hands'])==4
for k,v in all_assets.items():
    assert len(v['lods'])==2 and v['model']==v['lods'][0] and v['lods'][1]['triangles']<v['model']['triangles']*.72
    if k in m['assets']:
        assert abs(v['height']-v['stature'])<.08 and {'pelvis','head','eyes','spine','neck','shoulder.L','shoulder.R','wrist.L','wrist.R','knee.L','knee.R','foot.L','foot.R'}<=v['anchors'].keys()
        for lod in v['lods']:check_model(v,lod)
        names=[k,k+'-face']
    else:
        assert {'wrist','palm','elbow','grip','thumb','finger.1','finger.2','finger.3','finger.4'}<=v['anchors'].keys()
        assert v['anchors']['grip']==[0,0,0] and v['bounds']['min'][2]<-.45 and v['bounds']['max'][2]>.03
        assert v['gripFrame']['handleAxis']==[1,0,0] and v['gripFrame']['palmNormal']==[0,1,0]
        for lod in v['lods']:
            b=(ROOT/lod['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==lod['sha256'] and len(b)==lod['bytes']
            magic,ver,n,j,typ=struct.unpack_from('<4sIII4s',b);assert (magic,ver,n,typ)==(b'glTF',2,len(b),b'JSON')
            doc=json.loads(b[20:20+j]);pr=doc['meshes'][0]['primitives'][0];p=doc['accessors'][pr['attributes']['POSITION']]
            assert p['count']==lod['vertices'] and doc['accessors'][pr['indices']]['count']==lod['triangles']*3
            assert p['min'][1]<0<p['max'][1] or v['pose']=='open'
            assert len(doc['materials'])==1 and 'skins' not in doc
        names=[k,k+'-axe'] if v['pose']=='grip' else [k]
    for name in names:
        with Image.open(out/'previews'/f'{name}.jpg') as im:im.verify()
    for lod in v['lods']:assert (dist/'character-models'/Path(lod['path']).name).read_bytes()==(ROOT/lod['path']).read_bytes()
equipment=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets']['stone-axe']['grip']
assert all(v['gripFrame']['handleAxis']==equipment['handleAxis'] and v['gripFrame']['palmNormal']==equipment['palmNormal'] for v in m['hands'].values())
assert set(m['assets'])=={p['asset'] for p in m['layout']} and len({(p['x'],p['z']) for p in m['layout']})==12
gallery=dist/'character-gallery';parser=Links();parser.feed((gallery/'index.html').read_text());assert len(parser.img)==31 and len([u for u in parser.links if u.endswith('.glb')])==32
for url in parser.img+parser.links:
    p=gallery/url;assert (p/'index.html').is_file() if p.is_dir() else p.is_file(),url
print('PASS: 12 villagers, 4 independent arm poses, 32 GLB downloads, 31 verified preview links')
