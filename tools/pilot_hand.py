"""First-person anatomical arm extraction and finger rig for the approved pilot."""
import math
import numpy as np
from asset_geometry import Mesh,unit
from animation_rig import qaxis

def extract(pieces,anchors,side):
    a={k:np.asarray(v) for k,v in anchors.items()}
    w=a['wrist.'+side];el=a['elbow.'+side];sh=a['shoulder.'+side]
    kn=np.mean([a[f'finger.{side}.{f}.1'] for f in range(2,6)],axis=0)
    z=unit(kn-w)
    x=unit(a[f'finger.{side}.2.1']-a[f'finger.{side}.5.1'])
    x=unit(x-z*np.dot(x,z));y=np.cross(z,x)
    if np.dot(a[f'finger.{side}.1.4']-w,y)<0:x=-x;y=-y
    basis=np.array([x,y,z]);origin=kn+y*.021+z*.009
    transform=lambda q:(np.asarray(q)-origin)@basis.T
    direction=unit(w-el);sign=np.sign(sh[0])
    # Keep the continuous forearm and a portion of the upper sleeve. The root cut
    # is intentionally behind the camera. Clip using interpolated UVs and tints.
    mesh=Mesh()
    for piece in pieces:
        if piece['name'] not in ('skin','continuous wool tunic','continuous wool dress'):continue
        p=np.asarray(piece['p']);uv=np.asarray(piece['uv']);c=np.asarray(piece['c'])
        points=np.column_stack((p,uv,c))
        planes=(lambda v:sign*v[0]-abs(sh[0])-.006,
                lambda v:np.dot(v[:3]-el,direction)+.105)
        lookup={}
        for tri in piece['f']:
            poly=[points[i].copy() for i in tri]
            for plane in planes:
                if not poly:break
                out=[];prev=poly[-1];d0=plane(prev)
                for v in poly:
                    d1=plane(v)
                    if (d1>=0)!=(d0>=0):out.append(prev+(v-prev)*(d0/(d0-d1)))
                    if d1>=0:out.append(v)
                    prev=v;d0=d1
                poly=out
            if len(poly)<3:continue
            ids=[]
            for v in poly:
                key=tuple(np.round(v,7))
                if key not in lookup:lookup[key]=mesh.vert(transform(v[:3]),np.zeros(3),v[3:5].tolist(),v[5:8].tolist())
                ids.append(lookup[key])
            for j in range(1,len(ids)-1):
                if len(set((ids[0],ids[j],ids[j+1])))==3:mesh.tri(ids[0],ids[j],ids[j+1])
    # The half-space can intersect torso cloth as well as sleeve. Keep only
    # the connected cloth island that surrounds the anatomical forearm.
    p=np.asarray(mesh.p);cloth=np.asarray(mesh.uv)[:,0]>.5
    parent=np.arange(len(p))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    keys={}
    for i in np.flatnonzero(cloth):
        key=tuple(np.round(p[i],5))
        if key in keys:parent[root(i)]=root(keys[key])
        keys[key]=i
    triangles=np.asarray(mesh.i).reshape(-1,3)
    for a0,b,c in triangles:
        if cloth[a0]:parent[root(b)]=root(a0);parent[root(c)]=root(a0)
    groups={}
    for i in np.flatnonzero(cloth):groups.setdefault(root(i),[]).append(i)
    # Connected sleeve is close to the elbow-wrist axis; a torso fragment is not.
    e=transform(el);r=transform(w);d=r-e
    def distance(ids):
        q=p[ids];t=np.clip(((q-e)@d)/np.dot(d,d),-.5,1)
        return np.median(np.linalg.norm(q-(e+t[:,None]*d),axis=1))
    sleeve=min(groups.values(),key=distance)
    keep=~cloth;keep[sleeve]=True
    remap=np.cumsum(keep)-1
    mesh.i=remap[triangles[np.all(keep[triangles],axis=1)]].ravel().tolist()
    for attr in ('p','n','uv','c'):setattr(mesh,attr,[v for i,v in enumerate(getattr(mesh,attr)) if keep[i]])
    p=np.asarray(mesh.p);norm=np.zeros_like(p)
    # Weld positional normals within each material region to keep UV seam
    # duplicates from showing artificial facet edges.
    for a0,b,c in np.asarray(mesh.i).reshape(-1,3):
        n=np.cross(p[b]-p[a0],p[c]-p[a0]);norm[[a0,b,c]]+=n
    weld={}
    for i,(q,uv) in enumerate(zip(p,mesh.uv)):
        key=(*np.round(q,6),uv[0]>.5)
        weld[key]=weld.get(key,np.zeros(3))+norm[i]
    mesh.n=[unit(weld[(*np.round(q,6),uv[0]>.5)]).tolist() for q,uv in zip(p,mesh.uv)]
    result={'elbow':transform(el).tolist(),'wrist':transform(w).tolist(),'palm':transform(kn).tolist(),'grip':[0,0,0]}
    for f in range(1,6):
        for i in range(1,5):result[f'finger.{f}.{i}']=transform(a[f'finger.{side}.{f}.{i}']).tolist()
    return mesh,result

def smooth(a,b,t):
    v=np.clip((t-a)/(b-a),0,1);return v*v*(3-2*v)

class PilotHandRig:
    def __init__(self,spec,family):
        self.family='first-person';self.anchors=spec['anchors'];self.height=spec['height']
        self.bones=[];self.lookup={};a=self.anchors
        def add(name,parent,h,t):self.lookup[name]=len(self.bones);self.bones.append((name,parent,np.array(a[h]),np.array(a[t])))
        add('forearm',None,'elbow','wrist');add('wrist','forearm','wrist','palm');add('grip','wrist','grip','palm')
        for f in range(1,6):
            for i in range(1,4):
                name=f'finger.{f}.{i}'
                add(name,'wrist' if i==1 else f'finger.{f}.{i-1}',name,f'finger.{f}.{i+1}')
    def weights(self,points,triangles):
        p=np.asarray(points);n=len(p);a=self.anchors
        full=np.zeros((n,len(self.bones)));wr=np.asarray(a['wrist'])
        wrist=smooth(wr[2]-.03,wr[2]+.025,p[:,2])
        full[:,self.lookup['forearm']]=1-wrist;full[:,self.lookup['wrist']]=wrist
        # Nearest anatomical digit chain; never let adjacent fingers pull one another.
        distances=[];projections=[]
        for f in range(1,6):
            ds=[];fs=[]
            for i in range(1,4):
                _,_,h,t=self.bones[self.lookup[f'finger.{f}.{i}']]
                v=t-h;u=((p-h)@v)/np.dot(v,v)
                ds.append(np.linalg.norm(p-(h+np.clip(u,0,1)[:,None]*v),axis=1));fs.append(u)
            distances.append(np.array(ds).T);projections.append(np.array(fs).T)
        all_d=np.stack(distances,axis=1)
        nearest=np.argmin(all_d.min(2),axis=1)
        for f in range(1,6):
            d=distances[f-1];u=projections[f-1]
            sel=nearest==f-1
            # Base of digit blends into palm; tips are wholly finger-weighted.
            gate=smooth(-.20,.32,u[:,0])* (1-smooth(.012,.024,d.min(1))) * wrist * sel
            # Distal finger points can be behind their proximal projection.
            gate=np.maximum(gate,sel*wrist*(1-smooth(.011,.023,d[:,1:].min(1)))*smooth(.05,.45,u[:,0]))
            score=np.exp(-(d-d.min(1,keepdims=True))/.006)
            score/=score.sum(1,keepdims=True)
            full[:,self.lookup['wrist']]-=gate
            for i in range(1,4):full[:,self.lookup[f'finger.{f}.{i}']]=gate*score[:,i-1]
        order=np.argsort(-full,axis=1)[:,:4];w=np.take_along_axis(full,order,axis=1);w/=w.sum(1,keepdims=True)
        return order.astype('<u2'),w.astype('<f4')

def quaternion(axis,deg):
    r=math.radians(deg)/2;return [*(unit(axis)*math.sin(r)),math.cos(r)]

def hand_pose(rig,clip,t):
    # Open -> wrap -> release for inspection. Held tool models use a maintained
    # grip and small carry movement, not the opening/closing clip.
    amount=0 if clip=='idle' else (1-math.cos(2*math.pi*t))/2 if clip=='grip' else 1
    r={}
    for f in range(1,6):
        for i in range(1,4):
            name=f'finger.{f}.{i}';_,_,h,end=rig.bones[rig.lookup[name]]
            axis=np.cross(unit(end-h),[0,1,0])
            if f==1:
                # Thumb opposition: turn toward the palm centre, not away from it.
                target=np.array([-np.sign(h[0])*.75,.6,.15]);axis=np.cross(unit(end-h),unit(target))
                degrees=[23,28,18][i-1]
            else:degrees=[43,58,34][i-1]
            r[name]=quaternion(axis,degrees*amount)
    if clip in ('idle','carry'):
        r['forearm']=qaxis(1,2.2*math.sin(2*math.pi*t));r['wrist']=qaxis(0,1.8*math.sin(2*math.pi*t))
    return r,{}
