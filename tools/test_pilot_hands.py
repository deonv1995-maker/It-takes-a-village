"""Validate anatomy source parity, joint/clip contracts and equipment sockets."""
import hashlib,json
import numpy as np
from build_animation import ROOT,read_glb,accessor
from build_pilot_hands import OUT
from pilot_hand import PilotHandRig
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    m=json.loads((OUT/'manifest.json').read_text());characters=json.loads((ROOT/'art/character-pilot/manifest.json').read_text())['assets'];equipment=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets']
    for key,v in m['assets'].items():
        lod=v['lods'][0];path=ROOT/lod['path'];src=ROOT/lod['source']
        assert sha(path)==lod['sha256'] and sha(src)==v['sourceGeometry']['sha256']
        d,b=read_glb(path);sd,sb=read_glb(src);cd,cb=read_glb(ROOT/characters[v['character']]['lods'][0]['path'])
        def img(doc,buf):
            view=doc['bufferViews'][doc['images'][0]['bufferView']];return buf[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]
        assert img(d,b)==img(sd,sb)==img(cd,cb)
        p=d['meshes'][0]['primitives'][0];sp=sd['meshes'][0]['primitives'][0]
        for attr,index in sp['attributes'].items():assert np.array_equal(accessor(sd,sb,index),accessor(d,b,p['attributes'][attr]))
        assert np.array_equal(accessor(sd,sb,sp['indices']),accessor(d,b,p['indices']))
        pos=accessor(d,b,p['attributes']['POSITION']);j=accessor(d,b,p['attributes']['JOINTS_0']);w=accessor(d,b,p['attributes']['WEIGHTS_0'])
        assert len(accessor(d,b,p['indices']))//3==lod['triangles']<=5000
        rig=PilotHandRig(v,'first-person');assert lod['jointCount']==len(rig.bones)==18
        assert np.allclose(w.sum(1),1,atol=1e-6) and w.min()>=0 and j.max()<18
        assert all((w[j==rig.lookup[f'finger.{f}.{i}']]>0).any() for f in range(1,6) for i in range(1,4))
        skin=d['skins'][0];inv=accessor(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        globals_=[]
        for ii,(name,parent,h,t) in enumerate(rig.bones):
            node=d['nodes'][skin['joints'][ii]];assert node['name']==name
            mat=np.eye(4);mat[:3,3]=node['translation']
            if parent:mat=globals_[rig.lookup[parent]]@mat
            globals_.append(mat);assert np.allclose(mat@inv[ii],np.eye(4),atol=1e-6)
        assert [a['name'] for a in d['animations']]==v['clips']
        for clip in d['animations']:
            for channel in clip['channels']:
                samp=clip['samplers'][channel['sampler']];q=accessor(d,b,samp['output'])
                assert np.isfinite(q).all() and np.allclose(np.linalg.norm(q,axis=1),1) and np.array_equal(q[0],q[-1])
        if v['tool']:
            item=equipment[v['tool']]
            socket=d['nodes'][1+rig.lookup['grip']]
            attached=d['nodes'][socket['children'][-1]]
            assert attached['mesh']==1 and np.allclose(np.asarray(attached['translation'])+item['grip']['position'],0)
            ed,eb=read_glb(ROOT/item['model']['path'])
            for a,c in zip(d['meshes'][1]['primitives'],ed['meshes'][0]['primitives']):
                for name,ix in c['attributes'].items():assert np.array_equal(accessor(d,b,a['attributes'][name]),accessor(ed,eb,ix))
        print('PASS',key,'exact skin atlas, 18-joint bind, finger influences, clip and attachment contract')
if __name__=='__main__':main()
