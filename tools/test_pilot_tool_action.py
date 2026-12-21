"""Structural regression gate for a generated tool action, including paired grips."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from pilot_grip import shaft_profile, radial_clearance
from build_animation import ROOT, read_glb, accessor

def check(manifest_path):
    m=json.loads(Path(manifest_path).read_text())
    f=ROOT/m['path']
    assert hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256']
    source=ROOT/'art/character-pilot-grips/models'/f.name
    assert hashlib.sha256(source.read_bytes()).hexdigest()==m['sourceSha256']
    d,b=read_glb(f)
    original,original_bytes=read_glb(source)
    # Source buffers are immutable; pose changes only append animation data.
    assert b[:len(original_bytes)]==original_bytes
    for key in ('meshes','skins','materials','images','textures'):
        assert d[key]==original[key],key
    grip=json.loads((ROOT/'art/character-pilot-grips/manifest.json').read_text())['assets'][f.stem.removesuffix('-lod0')]
    assert len(d['skins'])==len(grip['hands'])
    source_tool=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets'][grip['tool']]
    root=next(i for i,n in enumerate(d['nodes']) if n['name']=='viewmodel/carry')
    parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])}
    def under_root(i):
        while i in parents:
            i=parents[i]
            if i==root:return True
        return False
    # One rigid animated ancestor guarantees both station transforms and all
    # finger-relative clearances stay invariant over every interpolated pose.
    tool=next(i for i,n in enumerate(d['nodes']) if n.get('mesh')==1)
    assert under_root(tool)
    carry=next(a for a in d['animations'] if a['name']=='carry')
    for ch in carry['channels']:
        i=ch['target']['node']
        if i==root:continue
        assert ch['target']['path']=='rotation'
        values=accessor(d,b,carry['samplers'][ch['sampler']]['output'])
        assert np.allclose(values,d['nodes'][i]['rotation'])
    matrices={}
    def world(i):
        if i in matrices:return matrices[i]
        n=d['nodes'][i]
        local=np.eye(4)
        local[:3,:3]=Rotation.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()
        local[:3,3]=n.get('translation',[0,0,0])
        matrices[i]=world(parents[i])@local if i in parents else local
        return matrices[i]
    tool_inverse=np.linalg.inv(world(tool))
    for index,hand in enumerate(grip['hands']):
        skin=d['skins'][index]
        mesh=next(i for i,n in enumerate(d['nodes']) if n.get('skin')==index)
        assert under_root(mesh) and all(under_root(i) for i in skin['joints'])
        p=d['meshes'][d['nodes'][mesh]['mesh']]['primitives'][0]
        pos=accessor(d,b,p['attributes']['POSITION'])
        j=accessor(d,b,p['attributes']['JOINTS_0'])
        w=accessor(d,b,p['attributes']['WEIGHTS_0'])
        inv=accessor(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        bind=np.array([world(i)@inv[k] for k,i in enumerate(skin['joints'])])
        q=np.einsum('nvij,nj->nvi',bind[j],np.column_stack((pos,np.ones(len(pos)))))
        q=np.sum(q*w[:,:,None],axis=1)@tool_inverse.T
        profile=shaft_profile(source_tool,hand['station'][0]+np.linspace(-.08,.08,17))
        clearance=radial_clearance(profile,q[:,:3])
        for fidx in range(1,6):
            mask=np.sum(w*np.isin(j,np.arange(3+(fidx-1)*3,6+(fidx-1)*3)),axis=1)>.65
            c=np.sort(clearance[mask])
            assert len(c)>10
            assert c[0]>=-.0035 and np.median(c[:max(4,len(c)//12)])<=.009,(index,fidx,c[0])

    assert len(d['animations'])==1+len(m['clips'])
    assert any(a['name']=='carry' for a in d['animations'])
    poses={}
    for name,spec in m['clips'].items():
        clip=next(a for a in d['animations'] if a['name']==name)
        assert clip['extras']['loop'] is spec['loop']
        assert all(clip['extras'][key]==val for key,val in spec.items() if key!='seconds')
        assert {ch['target']['path'] for ch in clip['channels']}=={'rotation','translation'}
        for ch in clip['channels']:
            sampler=clip['samplers'][ch['sampler']]
            t=accessor(d,b,sampler['input']).ravel()
            values=accessor(d,b,sampler['output'])
            assert len(t)==len(values) and np.all(np.diff(t)>0)
            assert np.isclose(t[0],0) and np.isclose(t[-1],spec['seconds'])
            if 'impactSeconds' in spec:
                assert np.any(np.isclose(t,spec['impactSeconds']))
            assert np.isfinite(values).all()
            assert np.max(np.abs(values-values[0]))>.001
            if spec['loop'] or 'impactSeconds' in spec:
                assert np.allclose(values[0],values[-1])
            else:
                assert not np.allclose(values[0],values[-1])
            for endpoint,label in [(0,spec.get('startPose','ready')),(-1,spec.get('endPose','ready'))]:
                key=(label,ch['target']['path'])
                if key in poses:assert np.allclose(poses[key],values[endpoint]),key
                else:poses[key]=values[endpoint].copy()
            assert d['nodes'][ch['target']['node']]['name']=='viewmodel/carry'
            if ch['target']['path']=='rotation':
                assert np.allclose(np.linalg.norm(values,axis=1),1,atol=1e-6)
    assert np.allclose(poses['ready','rotation'],[0,0,0,1])
    assert np.allclose(poses['ready','translation'],0)
    reports=m['contact'].get('hands',[m['contact']])
    assert len(reports)==len(grip['hands'])
    for report in reports:
        assert len(report['after'])==5
        assert all(v['closestMetres']>=-.0035 and v['contactMetres']<=.009 for v in report['after'])
    print('PASS',f.name,'source geometry, clip timings, pose return, digit contact')
if __name__=='__main__':
    for path in sys.argv[1:]:
        check(path)
