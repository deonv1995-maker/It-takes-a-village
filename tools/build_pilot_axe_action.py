"""Alpha 11E.6a candidate: derive a one-shot axe action from the approved carry GLB.

No source assets or gameplay files are modified. The shared carry root moves
the hand and attached equipment together; this is not yet full arm IK.
"""
import hashlib
import json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from pilot_grip import shaft_profile, radial_clearance
from build_animation import ROOT, read_glb, encode, accessor

SOURCE = ROOT / 'art/character-pilot-grips'
OUT = ROOT / 'art/character-pilot-actions'
# Seconds, camera-space pitch/yaw/roll degrees, translation metres.
KEYS = [
    (0.00, (0, 0, 0), (0, 0, 0)),
    (0.32, (30, -8, -8), (.015, .055, .08)),
    (0.48, (38, -10, -10), (.015, .075, .10)),
    (0.68, (-38, 10, 24), (.035, -.22, -.14)),
    (0.80, (-44, 12, 27), (.025, -.24, -.16)),
    (1.15, (0, 0, 0), (0, 0, 0)),
]
IMPACT = 0.68

def sample(t, keys=KEYS):
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = np.clip((t-a[0])/(b[0]-a[0]), 0, 1)
            u = u*u*(3-2*u)
            return tuple(np.asarray(a[i])*(1-u)+np.asarray(b[i])*u for i in (1,2))
    return np.zeros(3), np.zeros(3)

def correct_grip(d, raw, hand, tool_key="stone-axe", skin_index=0):
    """Refine the index finger against the actual exported shaft in bind space."""
    skin = d['skins'][skin_index]
    mesh_node = next(n for n in d['nodes'] if n.get('skin')==skin_index)
    primitive = d['meshes'][mesh_node['mesh']]['primitives'][0]
    pos = accessor(d, raw, primitive['attributes']['POSITION'])
    vertices = np.column_stack([pos, np.ones(len(pos))])
    j = accessor(d, raw, primitive['attributes']['JOINTS_0'])
    w = accessor(d, raw, primitive['attributes']['WEIGHTS_0'])
    inverse = accessor(d, raw, skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    parents = {c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])}
    ids = [i for i in skin['joints'] if d['nodes'][i]['name'].split('/')[-1].startswith('finger.2.')]
    base = Rotation.from_quat([d['nodes'][i]['rotation'] for i in ids])
    equipment = json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets'][tool_key]
    profile = shaft_profile(equipment, hand['station'][0]+np.linspace(-.08,.08,17))
    tool = next(i for i,n in enumerate(d['nodes']) if n.get('mesh')==1)
    masks = [np.sum(w*np.isin(j,np.arange(3+(f-1)*3,6+(f-1)*3)),axis=1)>.65 for f in range(1,6)]
    def clearance(x):
        changed = dict(zip(ids,(base*Rotation.from_rotvec(x.reshape(3,3))).as_quat()))
        matrices = {}
        def world(i):
            if i in matrices:return matrices[i]
            n=d['nodes'][i]
            local=np.eye(4)
            local[:3,:3]=Rotation.from_quat(changed.get(i,n.get('rotation',[0,0,0,1]))).as_matrix()
            local[:3,3]=n.get('translation',[0,0,0])
            matrices[i]=world(parents[i])@local if i in parents else local
            return matrices[i]
        bind=np.array([world(n)@inverse[k] for k,n in enumerate(skin['joints'])])
        q=np.einsum('nvij,nj->nvi',bind[j],vertices)
        q=np.sum(q*w[:,:,None],axis=1)@np.linalg.inv(world(tool)).T
        return radial_clearance(profile,q[:,:3])
    def metrics(clear):
        return [{'closestMetres':float(c.min()),'contactMetres':float(np.median(np.sort(c)[:max(4,len(c)//12)]))} for mask in masks for c in [clear[mask]]]
    initial=np.zeros(9)
    before=metrics(clearance(initial))
    def residual(x):
        c=clearance(x)[masks[1]]
        near=np.sort(c)[:max(4,len(c)//12)]
        return np.r_[np.minimum(c+.0025,0)*40, np.maximum(near-.004,0)*5, x*.004]
    opt=least_squares(residual,initial,bounds=(-.24,.24),max_nfev=80,ftol=1e-8)
    after=metrics(clearance(opt.x))
    assert all(v['closestMetres']>=-.0035 and v['contactMetres']<=.009 for v in after),after
    corrected=dict(zip(ids,(base*Rotation.from_rotvec(opt.x.reshape(3,3))).as_quat()))
    return corrected, {'before':before,'after':after,'maxJointDeltaDegrees':float(np.degrees(np.linalg.norm(opt.x.reshape(3,3),axis=1)).max())}

def build(asset_key='man-axe', clip_name='chop', keys=KEYS, impact=IMPACT, out=OUT, version='11E.6a-candidate', profiles=None):
    manifest = json.loads((SOURCE/'manifest.json').read_text())
    definition = manifest['assets'][asset_key]
    asset = definition['lods'][0]
    source = ROOT/asset['path']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == asset['sha256']
    d, raw = read_glb(source)
    root = next(i for i,n in enumerate(d['nodes']) if n['name']=='viewmodel/carry')
    mount = next(n for n in d['nodes'] if n['name']=='viewmodel/camera-mount')
    R = Rotation.from_quat(mount['rotation']).as_matrix()
    # Preserve the approved finger rotations at carry frame zero.
    carry = next(a for a in d['animations'] if a['name']=='carry')
    for ch in carry['channels']:
        if ch['target']['node'] != root and ch['target']['path']=='rotation':
            q = accessor(d,raw,carry['samplers'][ch['sampler']]['output'])[0].tolist()
            d['nodes'][ch['target']['node']]['rotation'] = q
    assert len(d['skins'])==len(definition['hands'])
    corrected, contacts = {}, []
    for index,hand in enumerate(definition['hands']):
        changes, report = correct_grip(d, raw, hand, definition['tool'], index)
        corrected.update(changes)
        contacts.append(report)
    contact = contacts[0] if len(contacts)==1 else {'hands':contacts}
    def append(values, kind):
        raw.extend(bytes(-len(raw)%4))
        off = len(raw); raw.extend(values.tobytes())
        d['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':values.nbytes})
        acc = {'bufferView':len(d['bufferViews'])-1,'componentType':5126,'count':len(values),'type':kind}
        if kind=='SCALAR': acc.update(min=[float(values.min())],max=[float(values.max())])
        d['accessors'].append(acc)
        return len(d['accessors'])-1
    # Carry and chop share the exact refined static finger pose.
    for ch in carry['channels']:
        node = ch['target']['node']
        if node in corrected and ch['target']['path']=='rotation':
            q = corrected[node].astype('<f4')
            d['nodes'][node]['rotation'] = q.tolist()
            sampler = carry['samplers'][ch['sampler']]
            count = d['accessors'][sampler['input']]['count']
            sampler['output'] = append(np.repeat(q[None,:],count,axis=0),'VEC4')
    if profiles is None:
        profiles = [(clip_name, keys, {'loop':False,'impactSeconds':impact})]
    clips = {}
    for name, motion, metadata in profiles:
        # Deduplicate in the actual storage precision (glTF FLOAT).
        times = np.unique(np.r_[np.linspace(0,motion[-1][0],47),[k[0] for k in motion]].astype('<f4'))
        angles, shifts = zip(*(sample(float(t),motion) for t in times))
        angles, shifts = np.array(angles), np.array(shifts)
        angles[[0,-1]] = [motion[0][1],motion[-1][1]]
        shifts[[0,-1]] = [motion[0][2],motion[-1][2]]
        rotations = Rotation.from_matrix(R.T @ Rotation.from_euler('xyz',angles,degrees=True).as_matrix() @ R).as_quat().astype('<f4')
        translations = (shifts @ R).astype('<f4')
        # Preserve identity endpoints exactly; prior action exports remain stable.
        for i in (0,-1):
            if not np.any(angles[i]):rotations[i] = [0,0,0,1]
            if not np.any(shifts[i]):translations[i] = 0
        ta = append(times,'SCALAR')
        clip = {'name':name,'extras':metadata,'samplers':[],'channels':[]}
        for path,values,kind in [('rotation',rotations,'VEC4'),('translation',translations,'VEC3')]:
            clip['channels'].append({'sampler':len(clip['samplers']),'target':{'node':root,'path':path}})
            clip['samplers'].append({'input':ta,'output':append(values,kind),'interpolation':'LINEAR'})
        d['animations'].append(clip)
        assert np.isfinite(rotations).all() and np.isfinite(translations).all()
        assert np.allclose(np.linalg.norm(rotations,axis=1),1)
        assert np.all(np.diff(times)>0)
        if 'impactSeconds' in metadata:
            assert np.any(np.isclose(times,metadata['impactSeconds']))
            assert np.allclose(translations[[0,-1]],0)
        # Preserve previous manifest key ordering and the clip event contract.
        clips[name]={'seconds':motion[-1][0],**{k:v for k,v in metadata.items() if k!='loop'},'loop':metadata['loop']}
    out.mkdir(parents=True,exist_ok=True)
    target = out/f'{asset_key}-lod0.glb'
    target.write_bytes(encode(d,raw))
    (out/'manifest.json').write_text(json.dumps({'version':version,'status':'unreviewed','sourceSha256':asset['sha256'],'path':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'clips':clips,'contact':contact,'limitations':['shared-root motion only','visual and runtime validation pending']},indent=2)+'\n')

if __name__=='__main__':
    build()
