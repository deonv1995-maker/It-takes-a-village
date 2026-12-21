"""Validate age proportions, source binding, stable gait defaults and both LODs."""
import json
import numpy as np
from build_animation import ROOT,read_glb,accessor
from build_npc_ages import OUT,MASTER,ROLES,Shape,sha
from pilot_rig import PilotRig
from pilot_gait import pose,walk_parameters

def run():
    m=json.loads((OUT/'manifest.json').read_text());recipe=json.loads((OUT/'recipes.json').read_text());masters=json.loads((MASTER/'manifest.json').read_text())['assets'];roles=json.loads(ROLES.read_text())['models']
    assert set(m['assets'])==set(recipe['assets'])
    for key,a in m['assets'].items():
        r=recipe['assets'][key];master=masters[r['master']]
        h=r.get('stature',roles[r['role']]['stature']);shape=Shape(master,recipe['profiles'][r['age']],h,r['age'])
        assert a['height']==h and len(a['lods'])==2
        assert a['lods'][0]['triangles']<=13000 and a['lods'][1]['triangles']<.72*a['lods'][0]['triangles']
        for name,v in master['anchors'].items(): assert np.allclose(a['anchors'][name],shape(np.array([v]))[0])
        relative_head=(h-a['anchors']['neck'][1])/h
        relative_legs=a['anchors']['hip.L'][1]/h
        if r['age']=='child':
            assert relative_head>.20 and relative_legs<.48
            assert a['anchors']['shoulder.L'][0]/h < master['anchors']['shoulder.L'][0]/master['height']
        elif r['age']=='elder':
            assert a['anchors']['head'][2]/h>master['anchors']['head'][2]/master['height']+.04
            assert m['clips'][key]['walk']['seconds']>1.2
        else:assert .14<relative_head<.18
        atlas=None
        for i,l in enumerate(a['lods']):
            src=ROOT/l['source'];target=ROOT/l['path']
            assert sha(src)==master['lods'][i]['sha256']==l['sourceSha256']
            assert sha(target)==l['sha256'] and target.stat().st_size==l['bytes']
            d,b=read_glb(target);od,ob=read_glb(src)
            v=d['bufferViews'][d['images'][0]['bufferView']];ov=od['bufferViews'][od['images'][0]['bufferView']]
            pixels=bytes(b[v['byteOffset']:v['byteOffset']+v['byteLength']]);old_pixels=bytes(ob[ov['byteOffset']:ov['byteOffset']+ov['byteLength']])
            if r['age']=='elder':assert pixels!=old_pixels
            else:assert pixels==old_pixels
            if atlas is not None:assert atlas==pixels
            atlas=pixels
            p=d['meshes'][0]['primitives'][0];op=od['meshes'][0]['primitives'][0]
            arr={k:accessor(d,b,v) for k,v in p['attributes'].items()};oarr={k:accessor(od,ob,v) for k,v in op['attributes'].items()}
            q=arr['POSITION'];idx=accessor(d,b,p['indices']).reshape(-1,3);oi=accessor(od,ob,op['indices']).reshape(-1,3)
            assert np.array_equal(idx,oi) and len(idx)==l['triangles']
            assert np.allclose(q,shape(oarr['POSITION']),atol=1e-6) and np.isclose(q[:,1].min(),0,atol=1e-6)
            assert abs(float(q[:,1].max())-h)<.025
            assert np.array_equal(arr['TEXCOORD_0'],oarr['TEXCOORD_0'])
            assert np.allclose(np.linalg.norm(arr['NORMAL'],axis=1),1,atol=1e-4)
            assert all(np.isfinite(v).all() for v in arr.values())
            assert arr['COLOR_0'].min()>=0 and arr['COLOR_0'].max()<=1.001
            orig=PilotRig(master,'humanoid');orig.set_surface_uv(oarr['TEXCOORD_0']);orig.set_surface_colors(oarr['COLOR_0']);j,w=orig.weights(oarr['POSITION'],oi)
            assert np.array_equal(j,arr['JOINTS_0']) and np.array_equal(w,arr['WEIGHTS_0'])
            assert np.allclose(w.sum(1),1,atol=1e-6) and j.max()<17 and len(d['skins'][0]['joints'])==17
            assert set(c['name'] for c in d['animations'])=={'idle','walk'}
            for clip in d['animations']:
                for ch in clip['channels']:
                    s=clip['samplers'][ch['sampler']];t=accessor(d,b,s['input']).ravel();values=accessor(d,b,s['output'])
                    assert np.isclose(t[-1],m['clips'][key][clip['name']]['seconds']) and np.all(np.diff(t)>0)
                    assert np.allclose(values[0],values[-1]) and np.isfinite(values).all()
                    if ch['target']['path']=='rotation':assert np.allclose(np.linalg.norm(values,axis=1),1,atol=1e-5)
        print('PASS',key,'height',h,'head ratio',round(relative_head,3),'leg ratio',round(relative_legs,3),flush=True)
    # Passing explicit default gait parameters should produce the same poses.
    for master in masters.values():
        rig=PilotRig(master,'humanoid')
        for t in np.linspace(0,1,25):
            a,b=pose(rig,'walk',t);c,d=pose(rig,'walk',t,parameters=walk_parameters(rig))
            assert a==c and np.array_equal(b['pelvis'],d['pelvis'])
    print('PASS default gait compatibility')
if __name__=='__main__':run()
