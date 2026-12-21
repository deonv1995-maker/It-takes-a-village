"""11E.7a: isolated profession appearance variants of the approved pilot masters.

Role configuration is sourced from the established character catalogue. Skin
binding uses the original semantic colors before the profession palette is applied.
"""
import hashlib,json,tempfile,subprocess
from pathlib import Path
import numpy as np
from build_animation import ROOT,read_glb,accessor,encode,derive
from garment_fit import clip_shell
from pilot_rig import PilotRig
from pilot_gait import pose
from character_geometry import SKIN,HAIR
OUT=ROOT/'art/npc-pilot'
MASTER=ROOT/'art/character-pilot'
ROLES=ROOT/'art/characters/recipes.json'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def normalized(n):
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)

def append(d,b,values,kind,component,target):
    values=np.ascontiguousarray(values)
    b.extend(bytes(-len(b)%4));off=len(b);b.extend(values.tobytes())
    d['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':values.nbytes,'target':target})
    a={'bufferView':len(d['bufferViews'])-1,'componentType':component,'count':len(values),'type':kind}
    if kind=='VEC3' and target==34962:a.update(min=values.min(0).tolist(),max=values.max(0).tolist())
    d['accessors'].append(a);return len(d['accessors'])-1

def wardrobe_layer(pos,idx,uv,colors,anchors,style):
    if style not in ('vest','apron'):
        return None
    cloth=(uv[:,0]>.5)&(uv[:,0]<.75)&(uv[:,1]>.25)&(uv[:,1]<.5)&(colors[:,0]>.4)
    triangles=idx[np.all(cloth[idx],axis=1)]
    assert len(triangles)>0
    pelvis=anchors['pelvis'][1];neck=anchors['neck'][1];shoulder=abs(anchors['shoulder.L'][0])
    # Open vest panels, and a bib apron with two narrow neck straps.
    if style=='vest':
        common=[(0,1,shoulder*.94),(0,-1,shoulder*.94),(1,1,neck-.035),(1,-1,-(pelvis+.08))]
        cuts=[common+[(2,-1,0),(0,-1,-.018)],
              common+[(2,-1,0),(0,1,-.018)],
              common+[(2,1,0)]]
    else:
        common=[(0,1,shoulder*.72),(0,-1,shoulder*.72),(1,1,neck-.17),(1,-1,-(pelvis-.16)),(2,-1,-.045)]
        strap=[(1,1,neck-.025),(1,-1,-(neck-.185)),(2,-1,-.045)]
        cuts=[common,strap+[(0,1,.065),(0,-1,-.032)],
              strap+[(0,1,-.032),(0,-1,.065)]]
    verts=[];faces=[]
    for planes in cuts:
        q,f=clip_shell(pos,triangles,planes)
        faces.extend(tuple(i+len(verts) for i in t) for t in f);verts.extend(q)
    verts=np.asarray(verts);faces=np.asarray(faces,dtype=np.int64)
    assert len(faces)>0
    # Follow the actual garment surface, not an independent cylinder.
    radial=verts.copy();radial[:,1]=0;radial=normalized(radial)
    verts+=radial*(.011 if style=='vest' else .016)
    if style=='apron':verts[:,2]+=.007
    n=np.zeros_like(verts)
    for f in faces:
        a,b,c=verts[f];n[f]+=np.cross(b-a,c-a)
    norms=normalized(n)
    # The cloth UV and pre-dye red channel preserve the rig's garment semantics.
    tex=np.column_stack((.505+.24*(.5+verts[:,0]*1.8),.255+.24*np.mod(verts[:,1]*1.6,1)))
    semantic=np.tile([.48,.40,.27],(len(verts),1))
    # The master is already near the mobile triangle budget; simplify the
    # new garment alone instead of reducing the approved head/body detail.
    budget=min(500,13000-len(idx))
    if len(faces)>budget:
        with tempfile.TemporaryDirectory() as folder:
            raw=Path(folder)/'input.json';result=Path(folder)/'mesh.json'
            raw.write_text(json.dumps([{'name':style,'p':verts.tolist(),'uv':tex.tolist(),'c':semantic.tolist(),'f':faces.tolist()}]))
            subprocess.run(['blender','-b','-t','4','--python-exit-code','1','-P',str(Path(__file__).with_name('decimate_character_pilot.py')),'--',str(raw),str(result),str(budget-8)],check=True,stdout=subprocess.DEVNULL)
            part=json.loads(result.read_text())[0]
            verts,norms,tex,semantic,faces=[np.asarray(part[k]) for k in ('p','n','uv','c','f')]
    return verts,norms,tex,semantic,faces

def transform(source,spec,role,variant,static):
    d,b=read_glb(source);p=d['meshes'][0]['primitives'][0]
    pos=accessor(d,b,p['attributes']['POSITION']).copy();norm=accessor(d,b,p['attributes']['NORMAL']).copy()
    uv=accessor(d,b,p['attributes']['TEXCOORD_0']).copy();colors=accessor(d,b,p['attributes']['COLOR_0']).copy()
    idx=accessor(d,b,p['indices']).reshape(-1,3).copy()
    # Catalogue stature sets height; build is relative to the resident of the
    # same master sex, bounded to avoid distorting the approved anatomy.
    scale=np.asarray(spec['scale']);pos*=scale;norm=normalized(norm/scale)
    original_count=len(pos)
    patch=wardrobe_layer(pos,idx,uv,colors,spec['anchors'],variant['layer'])
    if patch:
        q,n,t,c,f=patch
        pos=np.vstack((pos,q));norm=np.vstack((norm,n));uv=np.vstack((uv,t));colors=np.vstack((colors,c));idx=np.vstack((idx,f+original_count))
    assert len(pos)<65536 and len(idx)<=13000
    # Repackage only live geometry and atlas bytes, avoiding an unused copy of
    # the master buffers in each NPC asset.
    images=[]
    for image in d['images']:
        view=d['bufferViews'][image['bufferView']]
        off=view.get('byteOffset',0);images.append(bytes(b[off:off+view['byteLength']]))
    b=bytearray();d['bufferViews']=[];d['accessors']=[]
    for image,data in zip(d['images'],images):
        b.extend(bytes(-len(b)%4));off=len(b);b.extend(data)
        image['bufferView']=len(d['bufferViews'])
        d['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(data)})
    for name,arr,kind in [('POSITION',pos,'VEC3'),('NORMAL',norm,'VEC3'),('TEXCOORD_0',uv,'VEC2'),('COLOR_0',colors,'VEC3')]:
        p['attributes'][name]=append(d,b,arr.astype('<f4'),kind,5126,34962)
    p['indices']=append(d,b,idx.astype('<u4').reshape(-1),'SCALAR',5125,34963)
    d['nodes'][0]['name']=spec['id']
    static.write_bytes(encode(d,b))
    return len(idx),original_count

def dye(path,role,resident,layer,original_count):
    d,b=read_glb(path);p=d['meshes'][0]['primitives'][0]
    uv=accessor(d,b,p['attributes']['TEXCOORD_0']).copy()
    c=accessor(d,b,p['attributes']['COLOR_0']).copy()
    cloth=(uv[:,0]>.5)&(uv[:,0]<.75)&(uv[:,1]>.25)&(uv[:,1]<.5)
    skin=(uv[:,0]<.5)&(uv[:,1]<.5)
    hair=(uv[:,0]>.5)&(uv[:,0]<.75)&(uv[:,1]<.25)
    # Use existing character-palette IDs as subtle texture multipliers.
    for mask,palette,key in [(skin,SKIN,'skin'),(hair,HAIR,'hairColor')]:
        tint=np.clip(np.sqrt(np.array(palette[role[key]])/np.array(palette[resident[key]])),.48,1.)
        c[mask]*=tint
    if 'woman' in d['nodes'][0]['name'] or role['outfit'] in ('apron-dress','dress'):
        apron=cloth&(c[:,0]>.45);base=cloth&~apron
        c[base]=np.asarray(role['cloth'])*np.clip(c[base,1:2]/.35,.72,1.10)
        # Existing apron remains distinct and legible; earthy linen tint.
        c[apron]=np.asarray(role['accent'])*np.clip(c[apron,0:1]/.64,.78,1.15)
    else:
        tunic=cloth&(c[:,0]>.4)
        c[tunic]=np.asarray(role['cloth'])*np.clip(c[tunic,0:1]/.48,.8,1.1)
    if layer in ('vest','apron'):
        c[original_count:]=np.asarray(role['accent'])*(1 if layer=='vest' else .75)
        if layer=='apron':uv[original_count:,0]+=.25
    accessor(d,b,p['attributes']['COLOR_0'])[:]=c
    accessor(d,b,p['attributes']['TEXCOORD_0'])[:]=uv
    d['accessors'][p['attributes']['COLOR_0']].update(min=c.min(0).tolist(),max=c.max(0).tolist())
    d['asset']['generator']='ITAV Alpha 11E.7a NPC wardrobe pilot'
    path.write_bytes(encode(d,b))

def main():
    recipe=json.loads((OUT/'recipes.json').read_text());masters=json.loads((MASTER/'manifest.json').read_text())['assets']
    roles=json.loads(ROLES.read_text())['models'];cfg=json.loads((ROOT/'art/animation/recipes.json').read_text())
    clips=['idle','walk'];(OUT/'models').mkdir(exist_ok=True)
    manifest={'version':recipe['version'],'unit':'metres','sourceCatalogueSha256':sha(ROLES),'clips':{c:cfg['clips'][c] for c in clips},'assets':{}}
    for key,variant in recipe['assets'].items():
        master=masters[variant['master']];role=roles[key]
        resident=roles['villager-woman' if master['gender']=='female' else 'villager-man']
        height=role['stature'];s=height/master['height'];width=np.clip(role['build']/resident['build'],.91,1.13)
        scale=[float(s*width),s,float(s*(1+(width-1)*.6))]
        spec={**master,'id':key,'scale':scale,'height':height,'anchors':{k:(np.array(v)*scale).tolist() for k,v in master['anchors'].items()},
              'bounds':{k:(np.array(v)*scale).tolist() for k,v in master['bounds'].items()},'lods':[dict(l) for l in master['lods']]}
        lods=[]
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            for i,lod in enumerate(master['lods']):
                source=ROOT/lod['path'];assert sha(source)==lod['sha256']
                tmpfile=Path(tmp)/f'{key}-lod{i}.glb';target=OUT/'models'/f'{key}-lod{i}.glb'
                triangles,count=transform(source,spec,role,variant,tmpfile)
                spec['lods'][i]['triangles']=triangles
                record=derive(tmpfile,spec,'humanoid',clips,cfg,target,rig_factory=PilotRig,pose_fn=pose)
                dye(target,role,resident,variant['layer'],count)
                record.update(source=lod['path'],sourceSha256=lod['sha256'],sha256=sha(target),bytes=target.stat().st_size,layerTriangles=triangles-lod['triangles'])
                lods.append(record)
        assert lods[1]['triangles']<lods[0]['triangles']*.72
        manifest['assets'][key]={'label':role['label'],'role':role['role'],'gender':master['gender'],'master':variant['master'],'wardrobe':variant['layer'],'skinPalette':role['skin'],'hairPalette':role['hairColor'],'height':height,'bounds':spec['bounds'],'anchors':spec['anchors'],'scale':scale,'lods':lods}
        print(key,[l['triangles'] for l in lods],flush=True)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
