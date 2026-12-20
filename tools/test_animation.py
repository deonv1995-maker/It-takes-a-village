"""GLB contract tests: rest pose, normalized skinning, LOD/clip parity and source preservation."""
import json,hashlib
import numpy as np
from build_animation import ROOT,OUT,read_glb,accessor,source_spec
from animation_rig import Rig,rotations
def main():
 m=json.loads((OUT/'manifest.json').read_text())
 for k,v in m['assets'].items():
  spec=source_spec(k,v);rig=Rig(spec,v['rig'])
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
   if v.get('tool'):
    item=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets'][v['tool']]
    socket=1+rig.lookup['grip']
    assert d['nodes'][socket]['children']==[len(d['nodes'])-1]
    attached=d['nodes'][-1]
    assert attached['name']==v['tool'] and attached['mesh']==1
    assert np.allclose(np.array(item['grip']['position'])+attached['translation'],0)
    source,raw=read_glb(ROOT/item['model']['path'])
    assert len(d['meshes'][1]['primitives'])==len(source['meshes'][0]['primitives'])
    for dest,src in zip(d['meshes'][1]['primitives'],source['meshes'][0]['primitives']):
     for name,a in src['attributes'].items():
      assert np.array_equal(accessor(d,b,dest['attributes'][name]),accessor(source,raw,a))
     assert np.array_equal(accessor(d,b,dest['indices']),accessor(source,raw,src['indices']))
    rigid=accessor(d,b,attr['POSITION'])[:,2] > -.06
    assert np.allclose(w[rigid,1],1) and (j[rigid,1]==rig.lookup['wrist']).all()
   assert [x['name'] for x in d['animations']]==v['clips']
   for clip in d['animations']:
    for channel in clip['channels']:
     s=clip['samplers'][channel['sampler']];t=accessor(d,b,s['input']).ravel();q=accessor(d,b,s['output'])
     assert (np.diff(t)>0).all() and np.isclose(t[-1],m['clips'][clip['name']]['seconds'])
     assert np.allclose(np.linalg.norm(q,axis=1),1) and np.array_equal(q[0],q[-1])
    assert any(np.any(np.abs(accessor(d,b,s['output'])[:,:3])>.001) for s in clip['samplers'])
   print('PASS',k,'LOD',i,'skin, bind pose, source attributes, animation samples')
if __name__=='__main__':main()
