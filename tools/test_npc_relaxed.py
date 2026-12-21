"""Validate the relaxed candidate against original meshes, joint goals and floor."""
import json,numpy as np
from scipy.spatial.transform import Rotation
from build_animation import ROOT,read_glb,accessor
from build_npc_relaxed import OUT,sha
m=json.loads((OUT/'manifest.json').read_text())
for key,a in m['assets'].items():
 for lod in a['lods']:
  source=ROOT/lod['source'];path=ROOT/lod['path'];assert sha(source)==lod['sourceSha256'] and sha(path)==lod['sha256']
  d,b=read_glb(path);o,ob=read_glb(source);p=d['meshes'][0]['primitives'][0];op=o['meshes'][0]['primitives'][0];attrs=p['attributes']
  pos=accessor(d,b,attrs['POSITION']);old=accessor(o,ob,op['attributes']['POSITION']);norm=accessor(d,b,attrs['NORMAL'])
  for name in ('TEXCOORD_0','COLOR_0','JOINTS_0','WEIGHTS_0'):
   assert np.array_equal(accessor(d,b,attrs[name]),accessor(o,ob,op['attributes'][name])),name
  assert np.array_equal(accessor(d,b,p['indices']),accessor(o,ob,op['indices']))
  assert len(pos)==len(old) and np.max(np.linalg.norm(pos-old,axis=1))<a['height']*.025
  assert np.max(np.linalg.norm(pos-old,axis=1))>a['height']*.003
  assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.001)
  j=accessor(d,b,attrs['JOINTS_0']);w=accessor(d,b,attrs['WEIGHTS_0']);skin=d['skins'][0];bind=accessor(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  names={i:d['nodes'][i]['name'] for i in skin['joints']};jointid={name:i for i,name in enumerate(names.values())}
  parents={c:k for k,n in enumerate(d['nodes']) for c in n.get('children',[])}
  floors=[];gaps=[];ankleErrors=[]
  for clip in d['animations']:
   ch={(c['target']['node'],c['target']['path']):accessor(d,b,clip['samplers'][c['sampler']]['output']) for c in clip['channels']}
   count=len(next(iter(ch.values())))
   for k in range(count):
    globals={}
    for node in skin['joints']:
     rest=d['nodes'][node];q=ch[(node,'rotation')][k] if (node,'rotation') in ch else [0,0,0,1]
     mat=np.eye(4);mat[:3,:3]=Rotation.from_quat(q).as_matrix();mat[:3,3]=ch[(node,'translation')][k] if (node,'translation') in ch else rest['translation']
     globals[node]=(globals[parents[node]]@mat) if node in parents else mat
    matrices=np.array(list(globals.values()))@bind
    out=np.zeros_like(pos)
    for n in range(4):
     tr=matrices[j[:,n]]
     out+=w[:,n,None]*(np.einsum('nij,nj->ni',tr[:,:3,:3],pos)+tr[:,:3,3])
    assert np.isfinite(out).all()
    L=globals[skin['joints'][jointid['foot.L']]][:3,3];R=globals[skin['joints'][jointid['foot.R']]][:3,3]
    oldgap=abs(a['anchors']['ankle.L'][0]-a['anchors']['ankle.R'][0]);gaps.append(abs(L[0]-R[0])/oldgap)
    floors.append(out[:,1].min())
   for arr in ch.values():assert np.allclose(arr[0],arr[-1],atol=1e-5)
  assert max(gaps)<.86,(key,max(gaps))
  assert min(floors)>-.025,(key,min(floors))
  print(key,lod['path'],'max stance ratio',round(max(gaps),3),'floor min',round(min(floors),4))
