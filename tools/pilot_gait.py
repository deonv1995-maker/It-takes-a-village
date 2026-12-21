"""Analytic sagittal-plane foot targets for the humanoid review.
No world-controller or root-motion system: the step is in place.
"""
import math
import numpy as np
from animation_rig import rotations,qaxis

def walk_parameters(rig):
    # Keep the longer dress's gait narrower than trousers, using the same rig.
    return {'stride':rig.height*(.075 if rig.female else .105),
            'lift':rig.height*(.021 if rig.female else .033),'drop':rig.height*(.015 if rig.female else .021),'stance':.60}

def ankle_target(rig,side,t,parameters=None):
    p=walk_parameters(rig) if parameters is None else parameters
    phase=(t+(0 if side=='L' else .5))%1
    if phase<p['stance']:
        u=phase/p['stance'];z=p['stride']*(1-2*u);lift=0.
    else:
        u=(phase-p['stance'])/(1-p['stance'])
        z=p['stride']*(-math.cos(math.pi*u))
        lift=p['lift']*math.sin(math.pi*u)**2
    a=rig.anchors['ankle.'+side]
    return np.array([a[1]+lift,a[2]+z]),phase<p['stance']

def pose(rig,clip,t,parameters=None,arm_swing=1.):
    if clip!='walk':return rotations(rig,clip,t),{}
    p=walk_parameters(rig) if parameters is None else parameters
    a=rig.anchors
    drop=p['drop']-rig.height*.004*math.cos(4*math.pi*t)
    r={}
    for side in ('L','R'):
        h=np.array(a['hip.'+side][1:]);k=np.array(a['knee.'+side][1:]);f=np.array(a['ankle.'+side][1:])
        v1=k-h;v2=f-k;L1=np.linalg.norm(v1);L2=np.linalg.norm(v2)
        target,_=ankle_target(rig,side,t,p)
        target=target-(h+[-drop,0])
        u,v=-target[0],target[1]
        d=np.hypot(u,v);d=np.clip(d,abs(L1-L2)+1e-6,L1+L2-1e-6)
        theta=math.atan2(v,u)+math.acos(np.clip((L1*L1+d*d-L2*L2)/(2*L1*d),-1,1))
        theta2=math.atan2(v-L1*math.sin(theta),u-L1*math.cos(theta))
        rest1=math.atan2(v1[1],-v1[0]);rest2=math.atan2(v2[1],-v2[0])
        thigh=-math.degrees(theta-rest1);shin=-math.degrees(theta2-rest2)-thigh
        r['thigh.'+side]=qaxis(0,thigh);r['shin.'+side]=qaxis(0,shin);r['foot.'+side]=qaxis(0,-thigh-shin)
        phase=2*math.pi*(t+(0 if side=='L' else .5))
        r['upperArm.'+side]=qaxis(0,13*arm_swing*math.cos(phase))
        r['forearm.'+side]=qaxis(0,-5*arm_swing*(1+math.cos(phase)))
    r['spine']=qaxis(1,2*arm_swing*math.cos(2*math.pi*t));r['head']=qaxis(1,-1.5*arm_swing*math.cos(2*math.pi*t))
    return r,{'pelvis':np.array(a['pelvis'])+[0,-drop,0]}
