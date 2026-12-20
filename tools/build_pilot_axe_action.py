"""Alpha 11E.6a candidate: derive a one-shot axe action from the approved carry GLB.

No source assets or gameplay files are modified. The shared carry root moves
the hand and attached equipment together; this is not yet full arm IK.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from build_animation import ROOT, read_glb, encode

SOURCE = ROOT / 'art/character-pilot-grips'
OUT = ROOT / 'art/character-pilot-actions'
# Seconds, camera-space pitch/yaw/roll degrees, translation metres.
KEYS = [
    (0.00, (0, 0, 0), (0, 0, 0)),
    (0.32, (35, -12, -12), (.035, .10, .12)),
    (0.48, (48, -15, -15), (.04, .13, .13)),
    (0.68, (-38, 10, 8), (-.045, -.08, -.16)),
    (0.80, (-45, 12, 10), (-.05, -.10, -.18)),
    (1.15, (0, 0, 0), (0, 0, 0)),
]
IMPACT = 0.68

def sample(t):
    for a, b in zip(KEYS, KEYS[1:]):
        if t <= b[0]:
            u = np.clip((t-a[0])/(b[0]-a[0]), 0, 1)
            u = u*u*(3-2*u)
            return tuple(np.asarray(a[i])*(1-u)+np.asarray(b[i])*u for i in (1,2))
    return np.zeros(3), np.zeros(3)

def build():
    manifest = json.loads((SOURCE/'manifest.json').read_text())
    asset = manifest['assets']['man-axe']['lods'][0]
    source = ROOT/asset['path']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == asset['sha256']
    d, raw = read_glb(source)
    root = next(i for i,n in enumerate(d['nodes']) if n['name']=='viewmodel/carry')
    mount = next(n for n in d['nodes'] if n['name']=='viewmodel/camera-mount')
    R = Rotation.from_quat(mount['rotation']).as_matrix()
    # Preserve the approved finger rotations at carry frame zero.
    carry = next(a for a in d['animations'] if a['name']=='carry')
    from build_animation import accessor
    for ch in carry['channels']:
        if ch['target']['node'] != root and ch['target']['path']=='rotation':
            q = accessor(d,raw,carry['samplers'][ch['sampler']]['output'])[0].tolist()
            d['nodes'][ch['target']['node']]['rotation'] = q
    times = np.unique(np.r_[np.linspace(0, KEYS[-1][0], 47), [k[0] for k in KEYS]]).astype('<f4')
    angles, shifts = zip(*(sample(float(t)) for t in times))
    rotations = Rotation.from_matrix(R.T @ Rotation.from_euler('xyz', angles, degrees=True).as_matrix() @ R).as_quat().astype('<f4')
    translations = (np.asarray(shifts) @ R).astype('<f4')
    rotations[[0,-1]] = [0,0,0,1]
    translations[[0,-1]] = 0
    def append(values, kind):
        raw.extend(bytes(-len(raw)%4))
        off = len(raw); raw.extend(values.tobytes())
        d['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':values.nbytes})
        acc = {'bufferView':len(d['bufferViews'])-1,'componentType':5126,'count':len(values),'type':kind}
        if kind=='SCALAR': acc.update(min=[float(values.min())],max=[float(values.max())])
        d['accessors'].append(acc)
        return len(d['accessors'])-1
    ta = append(times,'SCALAR')
    clip = {'name':'chop','extras':{'loop':False,'impactSeconds':IMPACT},'samplers':[],'channels':[]}
    for path, values, kind in [('rotation',rotations,'VEC4'),('translation',translations,'VEC3')]:
        clip['channels'].append({'sampler':len(clip['samplers']),'target':{'node':root,'path':path}})
        clip['samplers'].append({'input':ta,'output':append(values,kind),'interpolation':'LINEAR'})
    d['animations'].append(clip)
    assert np.isfinite(rotations).all() and np.isfinite(translations).all()
    assert np.allclose(np.linalg.norm(rotations,axis=1),1)
    assert np.all(np.diff(times)>0) and np.any(np.isclose(times,IMPACT))
    assert np.allclose(translations[[0,-1]],0)
    OUT.mkdir(parents=True,exist_ok=True)
    target = OUT/'man-axe-lod0.glb'
    target.write_bytes(encode(d,raw))
    (OUT/'manifest.json').write_text(json.dumps({'version':'11E.6a-candidate','status':'unreviewed','sourceSha256':asset['sha256'],'path':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'clips':{'chop':{'seconds':KEYS[-1][0],'impactSeconds':IMPACT,'loop':False}},'limitations':['shared-root motion only','strict finger contact unresolved','visual and runtime validation pending']},indent=2)+'\n')

if __name__=='__main__':
    build()
