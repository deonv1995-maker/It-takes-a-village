"""Verify per-role changes, unchanged rig/animation, and valid both-LOD geometry."""
import json
import numpy as np
from build_animation import ROOT,read_glb,accessor
from build_npc_individuality import OUT,SOURCE,sha,hair_keep

def test():
    m=json.loads((OUT/'manifest.json').read_text());s=json.loads((SOURCE/'manifest.json').read_text());r=json.loads((OUT/'recipes.json').read_text())
    assert m['sourceManifestSha256']==sha(SOURCE/'manifest.json')
    assert set(m['assets'])==set(s['assets'])==set(r['assets'])
    for key,a in m['assets'].items():
        original=s['assets'][key];assert a['appearance']==r['assets'][key]
        assert a['anchors']==original['anchors'] and a['scale']==original['scale']
        assert len(a['lods'])==2 and a['lods'][1]['triangles']<a['lods'][0]['triangles']*.72
        for i,l in enumerate(a['lods']):
            old=original['lods'][i];src=ROOT/l['source'];target=ROOT/l['path']
            assert sha(src)==old['sha256']==l['sourceSha256'];assert sha(target)==l['sha256']
            d,b=read_glb(target);od,ob=read_glb(src)
            assert d['nodes']==od['nodes'] and d['skins']==od['skins'] and d['animations']==od['animations']
            assert np.array_equal(accessor(d,b,d['skins'][0]['inverseBindMatrices']),accessor(od,ob,od['skins'][0]['inverseBindMatrices']))
            for clip in d['animations']:
                for sample in clip['samplers']:
                    for k in ('input','output'):
                        assert np.array_equal(accessor(d,b,sample[k]),accessor(od,ob,sample[k]))
            p=d['meshes'][0]['primitives'][0];op=od['meshes'][0]['primitives'][0]
            arr={k:accessor(d,b,v) for k,v in p['attributes'].items()}
            old_arr={k:accessor(od,ob,v) for k,v in op['attributes'].items()}
            q=arr['POSITION'];idx=accessor(d,b,p['indices']).reshape(-1,3);oi=accessor(od,ob,op['indices']).reshape(-1,3)
            assert len(idx)==l['triangles']<=13000 and len(idx)==len(oi)-l['hairTrianglesRemoved']+l['accessoryTrianglesAdded']
            assert idx.max()<len(q) and all(len(x)==len(q) for x in arr.values())
            assert all(np.isfinite(x).all() for x in arr.values())
            assert np.allclose(np.linalg.norm(arr['NORMAL'],axis=1),1,atol=1e-4)
            assert np.allclose(arr['WEIGHTS_0'].sum(1),1,atol=1e-6) and arr['JOINTS_0'].max()<17
            assert arr['TEXCOORD_0'].min()>=0 and arr['TEXCOORD_0'].max()<=1
            assert arr['COLOR_0'].min()>=0 and arr['COLOR_0'].max()<=1.001
            if l['hairTrianglesRemoved']:
                u,v=old_arr['TEXCOORD_0'].T;hair=(u>.5)&(u<.75)&(v<.25)
                keep=oi[hair_keep(old_arr['POSITION'],oi,hair,original,a['appearance']['hairstyle'])];used=np.unique(keep);remap=np.full(len(hair),-1);remap[used]=np.arange(len(used))
                assert np.array_equal(idx[:len(keep)],remap[keep])
                assert np.array_equal(arr['JOINTS_0'][:len(used)],old_arr['JOINTS_0'][used])
                cap=arr['JOINTS_0'][len(used):]
                assert not len(cap) or np.all(cap[:,0]==4)
            else:
                assert np.array_equal(idx,oi) and np.array_equal(arr['JOINTS_0'],old_arr['JOINTS_0'])
                assert np.array_equal(arr['WEIGHTS_0'],old_arr['WEIGHTS_0'])
                assert not np.allclose(q,old_arr['POSITION'])
            for t,ot in zip(p.get('targets',[]),op.get('targets',[])):
                v=accessor(d,b,t['POSITION']);ov=accessor(od,ob,ot['POSITION'])
                if l['hairTrianglesRemoved']:
                    assert np.array_equal(v[:len(used)],ov[used]) and np.all(v[len(used):]==0)
                else:assert np.array_equal(v,ov)
            assert abs(q[:,1].min())<1e-5 and abs(q[:,1].max()-a['height'])<.05
            for im,om in zip(d['images'],od['images']):
                v=d['bufferViews'][im['bufferView']];ov=od['bufferViews'][om['bufferView']]
                assert b[v['byteOffset']:v['byteOffset']+v['byteLength']]==ob[ov['byteOffset']:ov['byteOffset']+ov['byteLength']]
        print('PASS',key,'two LODs, original animation and rig, fitted appearance')
if __name__=='__main__':test()
