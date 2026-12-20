"""Static pilot schema, source integrity and GLB budget regression tests."""
import hashlib,json,struct,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'art/character-pilot'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for file,h in json.loads((BASE/'source/source-hashes.json').read_text()).items():assert sha(BASE/'source'/file)==h,file
m=json.loads((BASE/'manifest.json').read_text());assert m['unit']=='metres' and set(m['assets'])=={'pilot-man','pilot-woman'}
for key,a in m['assets'].items():
    assert 1.5<a['height']<1.9
    assert all(n in a['anchors'] for n in ('head','neck','pelvis','spine','wrist.L','wrist.R','ankle.L','ankle.R'))
    for xyz in a['anchors'].values():assert len(xyz)==3 and all(math.isfinite(x) for x in xyz)
    assert len(a['lods'])==2 and a['lods'][0]['triangles']<=13000 and a['lods'][1]['triangles']<a['lods'][0]['triangles']*.72
    for l in a['lods']:
        f=ROOT/l['path'];b=f.read_bytes();assert len(b)==l['bytes'] and sha(f)==l['sha256']
        assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b));n,typ=struct.unpack_from('<I4s',b,12);assert typ==b'JSON';g=json.loads(b[20:20+n]);assert len(g['materials'])==len(g['images'])==len(g['meshes'])==1
        p=g['meshes'][0]['primitives'][0];assert g['accessors'][p['indices']]['count']==3*l['triangles'];pos=g['accessors'][p['attributes']['POSITION']];assert abs(pos['min'][1])<1e-5 and pos['max'][1]<1.95
        assert set(('POSITION','NORMAL','TEXCOORD_0','COLOR_0'))<=set(p['attributes'])
    for suffix in ('','-front','-profile','-face'):assert (BASE/'previews'/f'{key}{suffix}.jpg').stat().st_size>1000
    print(key, [l['triangles'] for l in a['lods']], 'validated')
