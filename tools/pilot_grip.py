"""Contact-aware review grips; original rig and equipment geometry remain immutable."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from pilot_hand import PilotHandRig
from build_animation import ROOT,read_glb,accessor

def shaft_profile(item, stations):
    """Measure actual timber mesh cross sections in the canonical tool frame."""
    d,b=read_glb(ROOT/item['model']['path'])
    points=[]
    for p in d['meshes'][0]['primitives']:
        if d['materials'][p['material']]['name']!='timber':continue
        vs=accessor(d,b,p['attributes']['POSITION'])
        points.extend(vs[accessor(d,b,p['indices']).reshape(-1,3)])
    triangles=np.asarray(points)
    rows=[]; radial=[]
    angles=np.arange(256)*2*np.pi/256
    directions=np.column_stack([np.cos(angles),np.sin(angles)])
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
        hull=ConvexHull(cross-center)
        normals,offsets=hull.equations[:,:2],hull.equations[:,2]
        projection=directions@normals.T
        limits=np.full_like(projection,np.inf)
        np.divide(-offsets,projection,out=limits,where=projection>1e-10)
        radial.append(limits.min(axis=1))
    return np.array(rows),np.array(radial)

def shaft_sections(item, stations):
    return shaft_profile(item,stations)[0]

def radial_clearance(profile,points):
    """Radial clearance to sampled convex cross sections, not a circle proxy."""
    sections,radial=profile
    q=np.asarray(points)
    section=np.clip(np.searchsorted(sections[:,0],q[:,0])-1,0,len(sections)-2)
    t=np.clip((q[:,0]-sections[section,0])/(sections[section+1,0]-sections[section,0]),0,1)
    center=sections[section,1:3]*(1-t[:,None])+sections[section+1,1:3]*t[:,None]
    yz=q[:,1:3]-center
    angle=np.mod(np.arctan2(yz[:,1],yz[:,0]),2*np.pi)*radial.shape[1]/(2*np.pi)
    a=np.floor(angle).astype(int)%radial.shape[1]; f=angle-np.floor(angle)
    b=(a+1)%radial.shape[1]
    r0=radial[section,a]*(1-f)+radial[section,b]*f
    r1=radial[section+1,a]*(1-f)+radial[section+1,b]*f
    return np.linalg.norm(yz,axis=1)-(r0*(1-t)+r1*t)

def make_profile(item,station):
    profile=shaft_profile(item,station+np.linspace(-.08,.08,17))
    mid=profile[0][8]
    # Palm pad lies at negative Y. Set centre beyond it with a positive clearance.
    return profile,mid

def solve(source,spec,item,station,side,roll=0):
    rig=PilotHandRig(spec,'first-person')
    d,b=read_glb(source);p=d['meshes'][0]['primitives'][0]
    vertices=accessor(d,b,p['attributes']['POSITION']).copy()
    joints,weights=rig.weights(vertices,accessor(d,b,p['indices']).reshape(-1,3))
    profile,mid=make_profile(item,station)
    # Map the measured tool station to a hand-space centre. A slight forward
    # position leaves room for a palm pad without moving the wrist or arm.
    center=np.array([0.,float(mid[3])+.003,.001])
    sense=-1 if side=="R" else 1
    # A real shaft rests diagonally across the palm: the little finger
    # sits closer to the wrist than the index finger. Match that anatomy.
    tilt=Rotation.from_euler('y',-sense*9,degrees=True).as_matrix()
    tool_rotation=Rotation.from_euler("z",sense*5,degrees=True).as_matrix()@tilt@np.diag([sense,sense,1])
    tool_rotation=tool_rotation@Rotation.from_euler("x",roll,degrees=True).as_matrix()
    actual=np.array([station,*mid[1:3]])
    def signed(q):
        local=(q-center)@tool_rotation+actual
        return radial_clearance(profile,local)
    result={};metrics={}
    for f in range(1,6):
        names=[f'finger.{f}.{i}' for i in range(1,4)]
        ids=[rig.lookup[n] for n in names]
        a=np.array([spec['anchors'][f'finger.{f}.{i}'] for i in range(1,5)])
        axis=tool_rotation[:,0]
        digit_center=center+axis*((a[0,0]-center[0])/axis[0])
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
            return q,head,np.array([*heads,head])
        def residual(x,penalty=18):
            q,tip,chain=sample(x);clear=signed(q)
            # Resist penetration on the exact deformed skin and encourage contact
            # using the closest samples, not the centre of the finger.
            near=np.sort(clear)[:max(4,len(clear)//12)]
            out=[np.minimum(clear+.0005,0)*penalty,near*.7,(x-ref)*.00025]
            # Thumb opposition brings the tip back toward the curled index.
            if f==1:
                target=np.array([np.sign(a[0,0])*.026,digit_center[1]+.017,digit_center[2]-.020])
                out.append((tip-target)*2.0)
            else:
                # fingertips should progress around the shaft, not merely touch
                # it from the same direction as the extended finger.
                # Follow the forward semicircle around the handle, rather than
                # letting the optimiser curl the finger into a fist below it.
                theta0=np.arctan2(a[0,2]-digit_center[2],a[0,1]-digit_center[1])
                if theta0<0:theta0+=2*np.pi
                lengths=np.linalg.norm(np.diff(a,axis=0),axis=1)
                r=float(mid[3])+(.009 if f!=5 else .007)
                theta=theta0-np.cumsum(lengths)/r
                targets=digit_center[1:]+r*np.stack([np.cos(theta),np.sin(theta)],axis=1)
                out.append(((chain[1:,1:]-targets)*(2.0 if f==2 else 4.0)).ravel())
            return np.concatenate(out)
        ref=np.array([32,0,42,0,25,0],float) if f==1 else np.array([38,0,65,0,37,0],float)
        bounds=([-15,-55,0,-35,0,-30],[100,55,110,35,85,30]) if f==1 else ([-8,-8,0,-7,0,-5],[75,8,110,7,80,5])
        candidates=[]
        for seed in (ref, np.array([12,0,85,0,60,0]), np.array([60,0,35,0,30,0]),np.array([0,0,30,0,30,0])):
            for penalty in (0,3,12,45):
                opt=least_squares(lambda x:residual(x,penalty),seed,bounds=bounds,max_nfev=95,ftol=1e-7)
                seed=opt.x
            candidates.append(opt)
        opt=min(candidates,key=lambda v:v.cost)
        q,tip,chain=sample(opt.x);clear=signed(q)
        metrics[str(f)]={'closestMetres':float(clear.min()),'contactMetres':float(np.median(np.sort(clear)[:max(4,len(clear)//12)])), 'tip':tip.tolist(), 'angles':opt.x.tolist()}
        for i,name in enumerate(names):
            result[name]=Rotation.from_rotvec(np.radians(opt.x[2*i])*axes[i][0]+np.radians(opt.x[2*i+1])*axes[i][1]).as_quat().tolist()
    # Canonical location: tool origin is translated by -grip.position.
    # The rig grip pivot is offset relative to that origin to align the measured centre.
    actual=np.array([station,*mid[1:3]])
    pivot=center-tool_rotation@(actual-np.array(item['grip']['position']))
    return result,pivot,metrics,center,actual,tool_rotation
