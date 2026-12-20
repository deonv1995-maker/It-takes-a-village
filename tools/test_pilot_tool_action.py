"""Structural regression gate for a generated one-handed tool action."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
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
    assert len(d['skins'])==1
    assert len(d['animations'])==2
    assert any(a['name']=='carry' for a in d['animations'])
    for name,spec in m['clips'].items():
        clip=next(a for a in d['animations'] if a['name']==name)
        assert clip['extras']['loop'] is spec['loop'] is False
        assert clip['extras']['impactSeconds']==spec['impactSeconds']
        assert {ch['target']['path'] for ch in clip['channels']}=={'rotation','translation'}
        for ch in clip['channels']:
            sampler=clip['samplers'][ch['sampler']]
            t=accessor(d,b,sampler['input']).ravel()
            values=accessor(d,b,sampler['output'])
            assert len(t)==len(values) and np.all(np.diff(t)>0)
            assert np.isclose(t[0],0) and np.isclose(t[-1],spec['seconds'])
            assert np.any(np.isclose(t,spec['impactSeconds']))
            assert np.isfinite(values).all() and np.allclose(values[0],values[-1])
            assert np.max(np.abs(values-values[0]))>.01
            assert d['nodes'][ch['target']['node']]['name']=='viewmodel/carry'
            if ch['target']['path']=='rotation':
                assert np.allclose(np.linalg.norm(values,axis=1),1,atol=1e-6)
                assert np.allclose(values[0],[0,0,0,1])
            else:
                assert np.allclose(values[0],0)
    assert len(m['contact']['after'])==5
    assert all(v['closestMetres']>=-.0035 and v['contactMetres']<=.009 for v in m['contact']['after'])
    print('PASS',f.name,'source geometry, clip timings, pose return, digit contact')
if __name__=='__main__':
    for path in sys.argv[1:]:
        check(path)
