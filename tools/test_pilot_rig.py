"""Check immutable geometry, shared joint/clip semantics and anatomical skin binding."""
import hashlib,json
import numpy as np
from build_animation import ROOT,read_glb,accessor
from build_pilot_rig import OUT
from pilot_rig import PilotRig
def main():
    original=json.loads((ROOT/'art/character-pilot/manifest.json').read_text())['assets']
    m=json.loads((OUT/'manifest.json').read_text())
    names=None
    for k,v in m['assets'].items():
        spec=original[k];rig=PilotRig(spec,'humanoid')
        assert names is None or names==list(rig.lookup)
        names=list(rig.lookup)
        for i,l in enumerate(v['lods']):
            path=ROOT/l['path'];source=ROOT/l['source']
            assert hashlib.sha256(path.read_bytes()).hexdigest()==l['sha256']
            assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['lods'][i]['sha256']
            d,b=read_glb(path);od,ob=read_glb(source)
            p=d['meshes'][0]['primitives'][0];op=od['meshes'][0]['primitives'][0]
            for name,a in op['attributes'].items():
                assert np.array_equal(accessor(d,b,p['attributes'][name]),accessor(od,ob,a))
            assert np.array_equal(accessor(d,b,p['indices']),accessor(od,ob,op['indices']))
            assert d['materials']==od['materials'] and d['images']==od['images']
            j=accessor(d,b,p['attributes']['JOINTS_0']);w=accessor(d,b,p['attributes']['WEIGHTS_0'])
            assert j.max()<len(names) and np.isfinite(w).all() and (w>=0).all() and np.allclose(w.sum(1),1,atol=1e-6)
            pos=accessor(d,b,p['attributes']['POSITION']);uv=accessor(d,b,p['attributes']['TEXCOORD_0'])
            skin=d['skins'][0];assert len(skin['joints'])==len(names)==l['jointCount']
            inv=accessor(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            globals_=[]
            for idx,(name,parent,h,tail) in enumerate(rig.bones):
                node=d['nodes'][skin['joints'][idx]];assert node['name']==name
                mat=np.eye(4);mat[:3,3]=node['translation']
                if parent:mat=globals_[rig.lookup[parent]]@mat
                globals_.append(mat)
                assert np.allclose(mat@inv[idx],np.eye(4),atol=1e-6)
            # Exposed fingertips must follow the wrist/hand, not the pelvis.
            for side in ('L','R'):
                sign=np.sign(spec['anchors']['wrist.'+side][0])
                mask=(pos[:,0]*sign>0)&(pos[:,1]<spec['anchors']['wrist.'+side][1]-.04)&(uv[:,0]<.5)&(uv[:,1]<.5)
                assert mask.any()
                assert np.allclose((w[mask]*(j[mask]==rig.lookup['hand.'+side])).sum(1),1,atol=1e-6)
            # Hair atlas is rigid to head at all LODs; no scalp openings due to mixed weights.
            hair=(uv[:,0]>.5)&(uv[:,0]<.75)&(uv[:,1]<.25)
            assert hair.any() and np.allclose((w[hair]*(j[hair]==rig.lookup['head'])).sum(1),1)
            assert [a['name'] for a in d['animations']]==v['clips']
            for clip in d['animations']:
                for ch in clip['channels']:
                    s=clip['samplers'][ch['sampler']];t=accessor(d,b,s['input']).ravel();q=accessor(d,b,s['output'])
                    assert (np.diff(t)>0).all() and np.isclose(t[-1],m['clips'][clip['name']]['seconds'])
                    assert np.array_equal(q[0],q[-1])
                    if ch['target']['path']=='rotation':assert np.allclose(np.linalg.norm(q,axis=1),1)
                    elif ch['target']['path']=='translation':assert q.shape[1]==3 and np.isfinite(q).all()
                    else:assert ch['target']['path']=='weights' and np.all(q==(1 if clip['name']=='walk' else 0))
            print('PASS',k,'LOD',i,'source geometry, bind matrices, weights, rigid hair/fingers, loop parity')
if __name__=='__main__':main()
