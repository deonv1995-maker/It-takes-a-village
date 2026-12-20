"""Contact-aware review grips; original rig and equipment geometry remain immutable."""
from functools import lru_cache
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from pilot_hand import PilotHandRig
from build_animation import ROOT,read_glb,accessor

def shaft_sections(item, stations):
    """Measure actual timber mesh cross sections in the canonical tool frame."""
    d,b=read_glb(ROOT/item['model']['path'])
    points=[]
    for p in d['meshes'][0]['primitives']:
        if d['materials'][p['material']]['name']!='timber':continue
        vs=accessor(d,b,p['attributes']['POSITION'])
        points.extend(vs[accessor(d,b,p['indices']).reshape(-1,3)])
    triangles=np.asarray(points)
    rows=[]
    for x in stations:
        cross=[]
        for tri in triangles:
            for a,c in zip(tri,np.roll(tri,1,axis=0)):
                if (a[0]<=x<c[0]) or (c[0]<=x<a[0]):
                    cross.append((a+(c-a)*(x-a[0])/(c[0]-a[0]))[1:])
        assert len(cross)>=6,(item['label'],x)
        cross=np.asarray(cross); center=(cross.max(0)+cross.min(0))/2
        radius=float(np.max(np.linalg.norm(cross-center,axis=1)))
        rows.append([x,*center,radius])
    return np.array(rows)

def make_profile(item,station):
    sections=shaft_sections(item,station+np.linspace(-.08,.08,17))
    mid=sections[8]
    # Palm pad lies at negative Y. Set centre beyond it with a positive clearance.
    return sections,mid

def solve(source,spec,item,station):
    rig=PilotHandRig(spec,'first-person')
    d,b=read_glb(source);p=d['meshes'][0]['primitives'][0]
    vertices=accessor(d,b,p['attributes']['POSITION']).copy()
    joints,weights=rig.weights(vertices,accessor(d,b,p['indices']).reshape(-1,3))
    sections,mid=make_profile(item,station)
    # Map the measured tool station to a hand-space centre. A slight forward
    # position leaves room for a palm pad without moving the wrist or arm.
    center=np.array([0.,float(mid[3])+.002,.015])
    hand_sections=sections.copy()
    hand_sections[:,0]-=station
    hand_sections[:,1:3]+=center[1:]-mid[1:3]
    def signed(q):
        y,z,r=[np.interp(q[...,0],hand_sections[:,0],hand_sections[:,i]) for i in (1,2,3)]
        return np.sqrt((q[...,1]-y)**2+(q[...,2]-z)**2)-r
    result={};metrics={}
    for f in range(1,6):
        names=[f'finger.{f}.{i}' for i in range(1,4)]
        ids=[rig.lookup[n] for n in names]
        a=np.array([spec['anchors'][f'finger.{f}.{i}'] for i in range(1,5)])
        # Skin vertices with clear dominant ownership by this digit; include blended
        # digit surfaces but avoid constraining unrelated palm/cloth islands.
        own=np.sum(weights*np.isin(joints,ids),axis=1)
        mask=own>.65
        v=vertices[mask];j=joints[mask];w=weights[mask]
        assert len(v)>10
        axes=[]
        for i in range(3):
            direction=a[i+1]-a[i];direction/=np.linalg.norm(direction)
            target=np.array([0.,1.,0.])
            if f==1:target=np.array([-np.sign(a[0,0])*.9,.45,.3])
            axis=np.cross(direction,target);axis/=np.linalg.norm(axis)
            spread=np.cross(direction,axis);spread/=np.linalg.norm(spread)
            axes.append((axis,spread))
        def sample(x):
            matrices=[];heads=[];parent=np.eye(3);head=a[0]
            for i in range(3):
                local=Rotation.from_rotvec(np.radians(x[2*i])*axes[i][0]+np.radians(x[2*i+1])*axes[i][1]).as_matrix()
                parent=parent@local
                matrices.append(parent);heads.append(head);head=head+parent@(a[i+1]-a[i])
            q=v*(1-np.sum(w*np.isin(j,ids),axis=1))[:,None]
            for ii,jid in enumerate(ids):
                weight=np.sum(w*(j==jid),axis=1)
                q+=weight[:,None]*((v-a[ii])@matrices[ii].T+heads[ii])
            return q,head
        def residual(x):
            q,tip=sample(x);clear=signed(q)
            # Resist penetration on the exact deformed skin and encourage contact
            # using the closest samples, not the centre of the finger.
            near=np.sort(clear)[:max(4,len(clear)//12)]
            out=[np.minimum(clear+.0005,0)*12,near*1.4,(x-ref)*.00016]
            # Thumb opposition brings the tip back toward the curled index.
            if f==1:
                target=np.array([np.sign(a[0,0])*.031,center[1]+.012,center[2]-.018])
                out.append((tip-target)*.65)
            else:
                # fingertips should progress around the shaft, not merely touch
                # it from the same direction as the extended finger.
                out.append(np.array([max(0,tip[2]-center[2]-.006)*1.5]))
            return np.concatenate(out)
        ref=np.array([32,0,42,0,25,0],float) if f==1 else np.array([38,0,65,0,37,0],float)
        bounds=([-15,-55,0,-35,0,-30],[100,55,110,35,85,30]) if f==1 else ([-12,-12,0,-12,0,-12],[100,12,115,12,85,12])
        candidates=[least_squares(residual,seed,bounds=bounds,max_nfev=110,ftol=1e-7) for seed in (ref, np.array([12,0,85,0,60,0]), np.array([60,0,35,0,30,0]))]
        opt=min(candidates,key=lambda v:v.cost)
        q,tip=sample(opt.x);clear=signed(q)
        metrics[str(f)]={'closestMetres':float(clear.min()),'contactMetres':float(np.median(np.sort(clear)[:max(4,len(clear)//12)])), 'angles':opt.x.tolist()}
        for i,name in enumerate(names):
            result[name]=Rotation.from_rotvec(np.radians(opt.x[2*i])*axes[i][0]+np.radians(opt.x[2*i+1])*axes[i][1]).as_quat().tolist()
    # Canonical location: tool origin is translated by -grip.position.
    # The rig grip pivot is offset relative to that origin to align the measured centre.
    actual=np.array([station,*mid[1:3]])
    pivot=center-(actual-np.array(item['grip']['position']))
    return result,pivot,metrics,center,actual
