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

# Geometry-level regression for the exact reported bug: a clipped torso ring
# must extend downwards with shared boundary vertices and outward face winding.
import numpy as np
from garment_fit import clip_shell,extend_tunic,belt_mesh
N=24;v=[];f=[]
for y in (0.,1.):
    for j in range(N):
        a=2*math.pi*j/N;v.append(np.array([math.sin(a),y,math.cos(a)]))
for j in range(N):
    k=(j+1)%N;f.extend(((j,k,N+j),(k,N+k,N+j)))
v,f=clip_shell(v,f,[(1,-1,-.25)])
base_count=len(f);base,center,hem=extend_tunic(v,f,.25,-1.)
assert len(base)==len(hem) and all(v[i][1]<-.9 for i in hem)
assert set(base)<=set(i for t in f[base_count:] for i in t)
for t in f[base_count:]:
    a,b,c=[v[i] for i in t];normal=np.cross(b-a,c-a);radial=(a+b+c)/3-center;radial[1]=0
    assert np.dot(normal,radial)>0,'Inward-facing tunic extension'
bv,bf=belt_mesh(v,base,center,.25)
for t in bf:
    a,b,c=[bv[i] for i in t];normal=np.cross(b-a,c-a);radial=(a+b+c)/3-center;radial[1]=0
    assert np.dot(normal,radial)>0,'Inward-facing belt'
print('Continuous hem and outward winding verified')

# Fitted apron must trace the same dress rings and sit outside the dress.
from garment_fit import extend_dress,fitted_apron
v=[];f=[]
for y in (0.,1.):
    for j in range(N):
        a=2*math.pi*j/N;v.append(np.array([math.sin(a),y,math.cos(a)]))
for j in range(N):
    k=(j+1)%N;f.extend(((j,k,N+j),(k,N+k,N+j)))
v,f=clip_shell(v,f,[(1,-1,-.25)]);before=len(f);base,center,rr,ang=extend_dress(v,f,.25,-5.)
assert rr[0]==base and len(rr)==13 and all(v[i][1]<-4.9 for i in rr[-1])
for t in f[before:]:
    a,b,c=[v[i] for i in t];normal=np.cross(b-a,c-a);radial=(a+b+c)/3-center;radial[1]=0
    assert np.dot(normal,radial)>0
av,af=fitted_apron(v,rr,ang,center);assert len(av)==12*25 and min(q[1] for q in av)>min(v[i][1] for i in rr[-1])
for ri in range(len(rr)-1):
    t=ri/(len(rr)-1);half=.73+.20*t;ring=np.array([v[i] for i in rr[ri]])
    for j in range(25):
        angle=(2*j/24-1)*half
        underlying=np.array([np.interp(angle,ang,ring[:,axis]) for axis in range(3)])
        assert .025<np.linalg.norm(av[ri*25+j]-underlying)<.20
print('Dress waist continuity and apron clearance verified')

# The source crown is a separate connected hair surface. Its actual exported
# triangle count must survive both LOD builds; the braid is still simplified.
from build_character_pilot import obj,morph,proxy
from hair_lod import split_crown
p,_,_=obj('base.obj');p=morph(p,'caucasian-female-young');hp,_,hf=proxy('braid01',p)
crown,strands=split_crown(hp,hf)
assert len(crown)==600 and len(crown)+len(strands)==len(hf)
for l in m['assets']['pilot-woman']['lods']:assert l['protected_hair_triangles']==len(crown)
for key in m['assets']:
    for suffix in ('-lod1','-crown-lod0','-crown-lod1'):assert (BASE/'previews'/f'{key}{suffix}.jpg').stat().st_size>1000
print('Hair crown topology and honest per-LOD inspection renders verified')
