"""GLB contract tests: rest pose, normalized skinning, LOD/clip parity and source preservation."""
import json,hashlib
import numpy as np
from build_animation import ROOT,OUT,read_glb,accessor
from animation_rig import Rig,rotations
def main():
 m=json.loads((OUT/'manifest.json').read_text())
 for k,v in m['assets'].items():
  spec=json.loads((ROOT/'art'/v['pack']/'manifest.json').read_text())['assets'][k];rig=Rig(spec,v['rig'])
  for i,l in enumerate(v['lods']):
   path=ROOT/l['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==l['sha256']
   d,b=read_glb(path);original=ROOT/l['source'];od,ob=read_glb(original)
   assert hashlib.sha256(original.read_bytes()).hexdigest()==spec['lods'][i]['sha256']
   attr=d['meshes'][0]['primitives'][0]['attributes'];oa=od['meshes'][0]['primitives'][0]['attributes']
   for a in oa:assert np.array_equal(accessor(d,b,attr[a]),accessor(od,ob,oa[a]))
   j=accessor(d,b,attr['JOINTS_0']);w=accessor(d,b,attr['WEIGHTS_0'])
   assert j.max()<l['jointCount'] and np.isfinite(w).all() and (w>=0).all() and np.allclose(w.sum(axis=1),1,atol=1e-6)
   skin=d['skins'][0];assert len(skin['joints'])==len(rig.bones)==l['jointCount']
   inverse=accessor(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
   global_m=[]
   for idx,(name,parent,h,tail) in enumerate(rig.bones):
    node=d['nodes'][idx+1];assert node['name']==name
    mat=np.eye(4);mat[:3,3]=node['translation']
    if parent: mat=global_m[rig.lookup[parent]]@mat
    global_m.append(mat)
    assert np.allclose(mat@inverse[idx],np.eye(4),atol=1e-6)
   assert [x['name'] for x in d['animations']]==v['clips']
   for clip in d['animations']:
    for channel in clip['channels']:
     s=clip['samplers'][channel['sampler']];t=accessor(d,b,s['input']).ravel();q=accessor(d,b,s['output'])
     assert (np.diff(t)>0).all() and np.isclose(t[-1],m['clips'][clip['name']]['seconds'])
     assert np.allclose(np.linalg.norm(q,axis=1),1) and np.array_equal(q[0],q[-1])
    assert any(np.any(np.abs(accessor(d,b,s['output'])[:,:3])>.001) for s in clip['samplers'])
   print('PASS',k,'LOD',i,'skin, bind pose, source attributes, animation samples')
if __name__=='__main__':main()
