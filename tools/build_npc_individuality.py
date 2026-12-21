"""NPC appearance-only refinement derived from the isolated 11E.7a art pack.

The source skeleton, animation accessors and clothing topology are unchanged.
Character-specific sculpt controls are bounded and applied in shared coordinates
to both detail levels; new hair accessories are rigidly weighted to the head.
"""
import json,copy
from pathlib import Path
import numpy as np
from build_animation import ROOT,read_glb,accessor,encode
from build_npc_pilot import OUT as SOURCE,sha,normalized
OUT=ROOT/'art/npc-individuality'

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bell(x,center,radius):
    return np.exp(-((x-center)/radius)**2)

def warp(points,spec,r,mask):
    p=np.asarray(points,dtype=float).copy()
    x,y,z=p.T;h=spec['height'];head=np.asarray(spec['anchors']['head']);neck=spec['anchors']['neck'][1]
    eye=np.asarray(spec['anchors']['eyes']);pel=spec['anchors']['pelvis'][1];spine=spec['anchors']['spine'][1]
    # Torso-only, bounded contour adjustments that fade before shoulder/elbow
    # and pelvis-leg articulation zones. Match all layers, including hidden skin.
    torso=(1-smooth(.13,.24,np.abs(x)))*smooth(pel-.30,pel-.14,y)*(1-smooth(neck-.13,neck-.045,y))
    contour=torso*(r['chest']*bell(y,spine+.075,.12)+r['waist']*bell(y,pel+.09,.09)+r['hip']*bell(y,pel-.09,.15))
    X=x*(1+contour);Z=z*(1+contour*.8)
    # Face-only shaping in metres. The same deformation is also applied to
    # feature meshes, so eyes/brows move with the surrounding face.
    jaw=bell(y,head[1]-.045,.045)*smooth(neck+.025,neck+.065,y)*(1-smooth(.085,.13,np.abs(x)))
    face=smooth(head[2]+.025,head[2]+.085,z)
    X+=x*(r['jaw']-1)*jaw
    Z+=face*(r['nose']*bell(x,0,.025)*bell(y,eye[1]-.034,.04)+r['cheeks']*bell(np.abs(x),.047,.028)*bell(y,eye[1]-.029,.036))
    Y=y.copy()
    # Preserve the approved hair crown. Shorten the actual posterior braid
    # smoothly toward its root; these remain distinct tied plaits, not new art.
    style=r['hairstyle']
    if style in ('short-braid','tied-braid'):
        pivot=neck+.06
        low=mask*(1-smooth(pivot-.035,pivot+.025,y))
        shorten={'short-braid':.70,'tied-braid':.45}[style]
        Y+=mask*shorten*np.maximum(0,pivot-y)
        if style=='short-braid':Z+=low*.012
        else:X+=low*.014
    return np.column_stack((X,Y,Z))

def morph_positions(pos,norm,spec,r,hair):
    new=warp(pos,spec,r,hair)
    # Transport existing split normals with the local inverse transpose; do
    # not weld the original UV seams or replace the approved smooth normals.
    eps=.00004
    j=np.stack([(warp(pos+np.eye(3)[i]*eps,spec,r,hair)-warp(pos-np.eye(3)[i]*eps,spec,r,hair))/(2*eps) for i in range(3)],axis=2)
    assert np.min(np.linalg.det(j))>.02
    return new,normalized(np.linalg.solve(j.transpose(0,2,1),norm[:,:,None]).squeeze(-1))

def cap_geometry(spec,lod):
    # Original close-fitting wool work cap with a rolled brim. Its silhouette
    # follows the skull envelope instead of recolouring hair polygons.
    h=spec['height'];head=np.asarray(spec['anchors']['head']);unit=h/1.84
    y0=head[1]+.067*unit;cz=head[2]+.006*unit
    rows=[(-.006,1.01),(.001,1.04),(.014,1.06),(.022,1.02),(.047,.98),(.074,.82),(.101,.53),(.120,.04)]
    seg=24 if lod==0 else 16
    p=[];uv=[];col=[];faces=[]
    for i,(dy,scale) in enumerate(rows):
        for k in range(seg):
            t=2*np.pi*k/seg
            p.append([.098*unit*scale*np.cos(t),y0+dy*unit,cz+.118*unit*scale*np.sin(t)])
            uv.append([.505+.24*(.5+.45*np.cos(t)),.255+.24*(.05+.9*i/(len(rows)-1))])
            col.append([.19,.16,.12])
    for i in range(len(rows)-1):
        for k in range(seg):
            a=i*seg+k;b=i*seg+(k+1)%seg;c=b+seg;d=a+seg
            faces.extend([(a,d,b),(b,d,c)])
    p.append([0,y0+.121*unit,cz]);uv.append([.625,.48]);col.append([.19,.16,.12])
    for k in range(seg):faces.append(((len(rows)-1)*seg+k,len(p)-1,(len(rows)-1)*seg+(k+1)%seg))
    p=np.asarray(p);idx=np.asarray(faces);n=np.zeros_like(p)
    for f in idx:n[f]+=np.cross(p[f[1]]-p[f[0]],p[f[2]]-p[f[0]])
    return p,normalized(n),np.asarray(uv),np.asarray(col),idx

def bun_geometry(spec,lod):
    # Compact coiled bun placed over the removed braid root. Shallow spiral
    # ribs give a woven shape without new material or texture dependencies.
    h=spec['height'];head=spec['anchors']['head'];neck=spec['anchors']['neck'][1]
    unit=h/1.69; center=np.array([.006*unit,neck+.075*unit,head[2]-.115*unit])
    rx,ry,rz=np.array([.052,.058,.048])*unit
    seg,rings=(24,12) if lod==0 else (16,8)
    p=[];uv=[];col=[];faces=[]
    for i in range(1,rings):
        phi=np.pi*i/rings
        for k in range(seg):
            t=2*np.pi*k/seg
            ripple=1+.065*np.cos(5*t+phi*9)
            p.append(center+np.array([rx*np.sin(phi)*np.cos(t)*ripple,ry*np.cos(phi),rz*np.sin(phi)*np.sin(t)*ripple]))
            uv.append([.505+.235*k/seg,.008+.23*i/rings]);col.append([1.,1.,1.])
    for i in range(rings-2):
        for k in range(seg):
            a=i*seg+k;b=i*seg+(k+1)%seg;c=b+seg;d=a+seg
            faces.extend([(a,b,d),(b,c,d)])
    top=len(p);p.append(center+[0,ry,0]);uv.append([.625,.01]);col.append([1,1,1])
    bottom=len(p);p.append(center-[0,ry,0]);uv.append([.625,.23]);col.append([1,1,1])
    for k in range(seg):
        faces.extend([(top,(k+1)%seg,k),((rings-2)*seg+k,(rings-2)*seg+(k+1)%seg,bottom)])
    p=np.asarray(p);idx=np.asarray(faces);n=np.zeros_like(p)
    for f in idx:n[f]+=np.cross(p[f[1]]-p[f[0]],p[f[2]]-p[f[0]])
    if np.sum(n*(p-center))<0:
        idx=idx[:,[0,2,1]];n=-n
    return p,normalized(n),np.asarray(uv),np.asarray(col),idx

def hair_keep(pos,idx,hair,spec,style):
    remove=np.all(hair[idx],axis=1)
    if style=='coiled':remove &= pos[idx,1].mean(axis=1)<spec['anchors']['neck'][1]+.05
    return ~remove

def replace_views(d,b,replacements):
    # Repack actual accessor views instead of retaining superseded geometry.
    data={}
    for i,a in replacements.items():
        acc=d['accessors'][i];view=acc['bufferView']
        assert acc.get('byteOffset',0)==0
        old=d['bufferViews'][view]
        assert not old.get('byteStride')
        arr=np.ascontiguousarray(a)
        data[view]=arr.tobytes()
        acc['count']=len(arr)
        if 'min' in acc:acc['min']=arr.min(axis=0).reshape(-1).tolist()
        if 'max' in acc:acc['max']=arr.max(axis=0).reshape(-1).tolist()
    out=bytearray()
    for i,view in enumerate(d['bufferViews']):
        data_i=data.get(i,bytes(b[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]))
        out.extend(bytes(-len(out)%4));view.update(byteOffset=len(out),byteLength=len(data_i));out.extend(data_i)
    return out

def build_one(src,target,spec,r,lod):
    d,b=read_glb(src);prim=d['meshes'][0]['primitives'][0]
    attrs=prim['attributes']
    arr={k:accessor(d,b,i).copy() for k,i in attrs.items()}
    idx=accessor(d,b,prim['indices']).reshape(-1,3).copy()
    pos=arr['POSITION'];uv=arr['TEXCOORD_0'];u,v=uv.T
    hair=(u>.5)&(u<.75)&(v<.25)
    assert not np.any(np.any(hair[idx],axis=1)&~np.all(hair[idx],axis=1))
    arr['POSITION'],arr['NORMAL']=morph_positions(pos,arr['NORMAL'],spec,r,hair)
    skin=(u<.5)&(v<.5);x,y,z=pos.T;head=spec['anchors']['head'];neck=spec['anchors']['neck'][1]
    # Taper short beard/stubble within lower face; geometry stays identical.
    if r['beard']:
        lower=(1-smooth(head[1]-.018,head[1]+.005,y))*smooth(neck+.035,neck+.075,y)
        side=1-smooth(.048,.080,np.abs(x));front=smooth(head[2]+.04,head[2]+.085,z)
        beard=skin*lower*side*front*r['beard']
        arr['COLOR_0']*=1-beard[:,None]*np.array([.65,.79,.84])
    old_count=len(idx);style=r['hairstyle'];removed=0;added=0
    targets=[{k:accessor(d,b,i).copy() for k,i in t.items()} for t in prim.get('targets',[])]
    if style in ('bald','cap','coiled'):
        # Explicitly remove original hair triangles (not a zero scale mesh).
        keep=hair_keep(pos,idx,hair,spec,style)
        idx=idx[keep];removed=int(old_count-len(idx))
        used=np.unique(idx);remap=np.full(len(pos),-1);remap[used]=np.arange(len(used));idx=remap[idx]
        arr={k:a[used] for k,a in arr.items()};targets=[{k:a[used] for k,a in t.items()} for t in targets]
        if style in ('cap','coiled'):
            p,n,t,c,f=(cap_geometry(spec,lod) if style=='cap' else bun_geometry(spec,lod));count=len(p);head_index=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']].index('head')
            extra={'POSITION':p,'NORMAL':n,'TEXCOORD_0':t,'COLOR_0':c,'JOINTS_0':np.tile([head_index,0,0,0],(count,1)),'WEIGHTS_0':np.tile([1,0,0,0],(count,1))}
            idx=np.vstack((idx,f+len(arr['POSITION'])));added=len(f)
            arr={k:np.vstack((a,extra[k])) for k,a in arr.items()}
            targets=[{k:np.vstack((a,np.zeros((count,a.shape[1])))) for k,a in t.items()} for t in targets]
    rep={i:arr[k].astype('<u2' if k=='JOINTS_0' else '<f4') for k,i in attrs.items()};rep[prim['indices']]=idx.reshape(-1).astype('<u4')
    for t,values in zip(prim.get('targets',[]),targets):
        for k,i in t.items():rep[i]=values[k].astype('<f4')
    new=replace_views(d,b,rep)
    d['asset']['generator']='ITAV Alpha 11E.7b NPC individuality'
    target.write_bytes(encode(d,new))
    return {'path':str(target.relative_to(ROOT)),'source':str(src.relative_to(ROOT)),'sourceSha256':sha(src),'sha256':sha(target),'bytes':target.stat().st_size,'triangles':len(idx),'jointCount':17,'hairTrianglesRemoved':removed,'accessoryTrianglesAdded':added}

def main():
    source=json.loads((SOURCE/'manifest.json').read_text());recipe=json.loads((OUT/'recipes.json').read_text())
    m={'version':recipe['version'],'sourceManifestSha256':sha(SOURCE/'manifest.json'),'clips':source['clips'],'assets':{}}
    (OUT/'models').mkdir(exist_ok=True)
    for key,r in recipe['assets'].items():
        a=copy.deepcopy(source['assets'][key]);lods=[]
        for i,l in enumerate(a['lods']):
            src=ROOT/l['path'];assert sha(src)==l['sha256']
            lods.append(build_one(src,OUT/'models'/f'{key}-lod{i}.glb',a,r,i))
        a.update(appearance=r,lods=lods)
        m['assets'][key]=a
        print(key,[l['triangles'] for l in lods],flush=True)
    (OUT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
if __name__=='__main__':main()
