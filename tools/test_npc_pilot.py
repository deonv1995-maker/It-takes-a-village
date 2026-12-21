"""Verify isolated NPC variants and shared animation/LOD contract."""
import json
import numpy as np
from build_animation import ROOT,read_glb,accessor
from build_npc_pilot import sha,OUT,MASTER,ROLES

def main():
    m=json.loads((OUT/'manifest.json').read_text())
    recipe=json.loads((OUT/'recipes.json').read_text())
    roles=json.loads(ROLES.read_text())['models']
    masters=json.loads((MASTER/'manifest.json').read_text())['assets']
    assert m['sourceCatalogueSha256']==sha(ROLES)
    assert set(m['assets'])==set(recipe['assets'])
    for key,a in m['assets'].items():
        role=roles[key];master=masters[a['master']]
        assert a['role']==role['role'] and a['height']==role['stature']
        assert a['gender']==master['gender']
        assert len(a['lods'])==2 and a['lods'][0]['triangles']<=13000
        assert a['lods'][1]['triangles']<a['lods'][0]['triangles']*.72
        for name,anchor in master['anchors'].items():
            assert np.allclose(np.array(anchor)*a['scale'],a['anchors'][name])
        for i,l in enumerate(a['lods']):
            source=ROOT/l['source'];model=ROOT/l['path']
            assert sha(source)==l['sourceSha256']==master['lods'][i]['sha256']
            assert sha(model)==l['sha256'] and model.stat().st_size==l['bytes']
            d,b=read_glb(model);orig,ob=read_glb(source)
            assert len(d['skins'])==len(d['meshes'])==len(d['materials'])==len(d['images'])==1
            assert len(d['skins'][0]['joints'])==l['jointCount']==17
            p=d['meshes'][0]['primitives'][0];op=orig['meshes'][0]['primitives'][0]
            pos=accessor(d,b,p['attributes']['POSITION'])
            old=accessor(orig,ob,op['attributes']['POSITION'])
            uv=accessor(d,b,p['attributes']['TEXCOORD_0'])
            colors=accessor(d,b,p['attributes']['COLOR_0'])
            assert np.allclose(pos[:len(old)],old*np.array(a['scale']),atol=1e-6)
            assert abs(float(pos[:,1].min()))<1e-5 and abs(float(pos[:,1].max())-a['height'])<.012
            assert np.isfinite(pos).all() and np.isfinite(colors).all() and np.isfinite(uv).all()
            assert colors.min()>=0 and colors.max()<=1.001 and uv.min()>=0 and uv.max()<=1.001
            idx=accessor(d,b,p['indices']).ravel()
            assert len(idx)==3*l['triangles'] and idx.max()<len(pos)
            original_idx=accessor(orig,ob,op['indices']).ravel()
            assert np.array_equal(idx[:len(original_idx)],original_idx)
            assert (l['layerTriangles']>0)==(a['wardrobe'] in ('vest','apron'))
            assert l['triangles']==master['lods'][i]['triangles']+l['layerTriangles']
            w=accessor(d,b,p['attributes']['WEIGHTS_0']);j=accessor(d,b,p['attributes']['JOINTS_0'])
            assert len(w)==len(pos) and np.allclose(w.sum(1),1,atol=1e-6)
            assert np.all(w>=0) and j.max()<17
            assert set(c['name'] for c in d['animations'])=={'idle','walk'}
            for clip in d['animations']:
                assert clip['extras']=={'loop':True,'inPlace':True}
                for ch in clip['channels']:
                    s=clip['samplers'][ch['sampler']]
                    t=accessor(d,b,s['input']).ravel();q=accessor(d,b,s['output'])
                    assert len(t)==len(q) and np.all(np.diff(t)>0)
                    assert np.isfinite(q).all() and np.allclose(q[0],q[-1])
                    if ch['target']['path']=='rotation':assert np.allclose(np.linalg.norm(q,axis=1),1,atol=1e-5)
        print('PASS',key, 'two LODs, immutable anatomy source, wardrobe geometry, normalized rig, idle/walk')
if __name__=='__main__':main()
