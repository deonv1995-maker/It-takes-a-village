"""Regression gates for contact poses, unchanged geometry, and two-hand attachment."""
import hashlib,json
import numpy as np
from scipy.spatial.transform import Rotation
from build_animation import ROOT,read_glb,accessor
from build_pilot_grips import OUT
from pilot_grip import shaft_sections

def main():
    m=json.loads((OUT/'manifest.json').read_text())
    equip=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets']
    assert len(m['assets'])==5
    for key,v in m['assets'].items():
        path=ROOT/v['lods'][0]['path'];d,b=read_glb(path)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==v['lods'][0]['sha256']
        assert len(d['skins'])==len(v['hands'])
        assert len(d['meshes'])==len(v['hands'])+1
        assert len(d['scenes'][0]['nodes'])==1
        assert len(d['animations'])==1 and d['animations'][0]['name']=='carry'
        parents={c:i for i,n in enumerate(d['nodes']) for c in n.get('children',[])}
        clip=d['animations'][0]
        rotations={}
        for channel in clip['channels']:
            a=accessor(d,b,clip['samplers'][channel['sampler']]['output'])
            assert np.isfinite(a).all() and np.allclose(np.linalg.norm(a,axis=1),1,atol=1e-6) and np.array_equal(a[0],a[-1])
            rotations[channel['target']['node']]=a[0]
        def world(i):
            node=d['nodes'][i]; mat=np.eye(4)
            mat[:3,:3]=Rotation.from_quat(rotations.get(i,[0,0,0,1])).as_matrix()
            mat[:3,3]=node.get('translation',[0,0,0])
            return world(parents[i])@mat if i in parents else mat
        item=equip[v['tool']];ed,eb=read_glb(ROOT/item['model']['path'])
        equipment_node=next(i for i,n in enumerate(d['nodes']) if n.get('mesh')==1)
        for a,c in zip(d['meshes'][1]['primitives'],ed['meshes'][0]['primitives']):
            for name,ix in c['attributes'].items():assert np.array_equal(accessor(d,b,a['attributes'][name]),accessor(ed,eb,ix))
        tool_world=world(equipment_node)
        tri_total=0
        for index,h in enumerate(v['hands']):
            skin=d['skins'][index];assert len(skin['joints'])==18
            mesh_node=next(i for i,n in enumerate(d['nodes']) if n.get('skin')==index)
            primitive=d['meshes'][d['nodes'][mesh_node]['mesh']]['primitives'][0]
            sd,sb=read_glb(ROOT/h['source']);sp=sd['meshes'][0]['primitives'][0]
            for name,ix in sp['attributes'].items():assert np.array_equal(accessor(d,b,primitive['attributes'][name]),accessor(sd,sb,ix))
            tri_total+=len(accessor(d,b,primitive['indices']))//3
            for metric in h['metrics'].values():
                assert metric['closestMetres']>=-.003
                assert metric['contactMetres']<=.008
            station=tool_world@np.array([*h['station'],1])
            assert np.allclose(station[:3],np.array(h['center'])+np.array(h.get('offset',[0,0,0])),atol=1e-6)
            # Independently evaluate each exported skin at frame zero using its
            # skin matrices, then validate actual digit sample contact to shaft.
            pos=accessor(d,b,primitive['attributes']['POSITION']);j=accessor(d,b,primitive['attributes']['JOINTS_0']);w=accessor(d,b,primitive['attributes']['WEIGHTS_0'])
            inv=accessor(d,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            bind=np.array([world(n)@inv[ii] for ii,n in enumerate(skin['joints'])])
            q=np.einsum('nvij,nj->nvi',bind[j],np.column_stack((pos,np.ones(len(pos)))))
            q=np.sum(q*w[:,:,None],axis=1)@np.linalg.inv(tool_world).T
            sections=shaft_sections(item,h['station'][0]+np.linspace(-.08,.08,17))
            yy,zz,rr=[np.interp(q[:,0],sections[:,0],sections[:,k]) for k in (1,2,3)]
            clear=np.hypot(q[:,1]-yy,q[:,2]-zz)-rr
            for f in range(1,6):
                ids=np.arange(3+(f-1)*3,6+(f-1)*3)
                sel=np.sum(w*np.isin(j,ids),axis=1)>.65
                contact=np.sort(clear[sel])
                assert len(contact)>10
                assert contact[0]>=-.0035,(key,index,f,contact[0])
                assert np.median(contact[:max(4,len(contact)//12)])<=.009
        assert tri_total==v['lods'][0]['triangles']<=10000
        print('PASS',key,len(v['hands']),'hands; geometry parity, shaft-relative contacts, shared carry rig')
if __name__=='__main__':main()
