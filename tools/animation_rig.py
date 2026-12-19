"""Anchor-driven reusable rig families; glTF coordinates (+Y up, +Z forward).
Rest rotations are identity, local translations derived from canonical art anchors.
Motion data is visual preproduction, not a controller or gameplay system.
"""
import math
import numpy as np

class Rig:
    def __init__(self, spec, family):
        self.anchors=spec['anchors']; self.family=family; self.height=spec['height']
        self.bones=[];self.lookup={}
        a=self.anchors
        def add(name,parent,head,tail):
            self.lookup[name]=len(self.bones)
            self.bones.append((name,parent,np.array(a[head] if isinstance(head,str) else head,dtype=float),np.array(a[tail] if isinstance(tail,str) else tail,dtype=float)))
        if family=='humanoid':
            add('root',None,[0,0,0],'pelvis')
            add('pelvis','root','pelvis','spine');add('spine','pelvis','spine','neck')
            add('neck','spine','neck','head');add('head','neck','head',[0,self.height,0])
            for side in ('L','R'):
                for name,parent,head,tail in [('upperArm','spine','shoulder','elbow'),('forearm','upperArm','elbow','wrist'),('hand','forearm','wrist','palm'),('thigh','pelvis','hip','knee'),('shin','thigh','knee','ankle'),('foot','shin','ankle','foot')]:
                    add(name+'.'+side,parent if parent in ('pelvis','spine') else parent+'.'+side,head+'.'+side,tail+'.'+side)
        else:
            add('root',None,[0,0,0],'spine')
            add('body','root','spine','neck');add('neck','body','neck','head')
            add('head','neck','head','nose')
            tail=a['tail']; bottom=spec['bounds']['min'][2]
            add('tail','body','tail',[tail[0],tail[1]*.85,bottom])
            for side in ('L','R'):
                if family=='quadruped':
                    for limb in ('front','hind'):
                        p=f'{limb}.{side}.'
                        add(limb+'Upper.'+side,'body',p+'root',p+'joint')
                        add(limb+'Lower.'+side,limb+'Upper.'+side,p+'joint',p+'ankle')
                        add(limb+'Foot.'+side,limb+'Lower.'+side,p+'ankle',p+'contact')
                else:
                    p=f'leg.{side}.'
                    add('legUpper.'+side,'body',p+'root',p+'joint')
                    add('legLower.'+side,'legUpper.'+side,p+'joint',p+'ankle')
                    add('legFoot.'+side,'legLower.'+side,p+'ankle',p+'contact')
                    add('wing.'+side,'body',f'wing.{side}.root',f'wing.{side}.tip')
    def weights(self,points):
        """Region-restricted segment weights. Reserve root for global motion only.
        Soft hand/forearm and limb transitions; no cross-body limb contamination.
        """
        n=len(points); ji=np.zeros((n,4),dtype='<u2'); wt=np.zeros((n,4),dtype='<f4');a=self.anchors
        for i,p in enumerate(points):
            x,y,z=p;side='L' if x<0 else 'R';suffix='.'+side
            if self.family=='humanoid':
                sh=abs(a['shoulder'+suffix][0]); wrist=abs(a['wrist'+suffix][0])
                if y > a['neck'][1]-.015*self.height:
                    names=['head','neck']
                elif abs(x)>sh*.88 and y>a['pelvis'][1]*.68 and (abs(x)>sh*1.06 or y>a['spine'][1]):
                    names=[k+suffix for k in ('upperArm','forearm','hand')]+['spine']
                elif y<a['pelvis'][1]*.94 and abs(x)<wrist*.72:
                    names=[k+suffix for k in ('thigh','shin','foot')]+['pelvis']
                else:names=['pelvis','spine','neck']
            else:
                spine=a['spine'];head=a['head'];neck=a['neck'];tail=a['tail']
                if z>neck[2]*.83 and y>spine[1]*.80: names=['neck','head','body']
                elif z<tail[2]*1.04 and y>spine[1]*.72:names=['tail','body']
                elif self.family=='quadruped' and y<spine[1]*.96 and abs(x)>abs(a['front'+suffix+'.root'][0])*.66:
                    limb='front' if z>0 else 'hind'
                    names=[limb+k+suffix for k in ('Upper','Lower','Foot')]+['body']
                elif self.family=='poultry' and y<spine[1]*.68:
                    names=[k+suffix for k in ('legUpper','legLower','legFoot')]+['body']
                elif self.family=='poultry' and abs(x)>abs(a['wing'+suffix+'.root'][0])*.76:
                    names=['wing'+suffix,'body']
                else:names=['body','neck','tail']
            d=[]
            for name in names:
                idx=self.lookup[name];_,_,h,t=self.bones[idx];v=t-h
                f=np.clip(np.dot(p-h,v)/max(np.dot(v,v),1e-10),0,1)
                ds=np.linalg.norm(p-(h+v*f))
                # Smooth, local four-bone blend; avoid distant soft-tissue influence.
                d.append((ds,idx))
            d.sort(); d=d[:4]
            scores=np.array([math.exp(-(v-d[0][0])/max(self.height*.025,.008)) for v,_ in d])
            scores/=scores.sum()
            ji[i,:len(d)]=[idx for _,idx in d];wt[i,:len(d)]=scores
        return ji,wt

def qaxis(axis,degrees):
    rad=math.radians(degrees)*.5; v=[0.,0.,0.,math.cos(rad)];v[axis]=math.sin(rad);return v

def rotations(rig,clip,t):
    """Normalized phases; root stays in-place, no simulated movement/IK."""
    p=2*math.pi*t; wave=math.sin(p); cyc=(1-math.cos(p))*.5
    r={};f=rig.family
    def setr(name,deg,axis=0):
        if name in rig.lookup:r[name]=qaxis(axis,deg)
    if clip=='idle':
        setr('spine' if f=='humanoid' else 'body',1.3*wave,2)
        setr('head',3*wave,1);setr('tail',5*wave,1)
    elif clip=='walk':
        if f=='humanoid':
            for side,sign in [('L',1),('R',-1)]:
                phase=sign*wave
                setr('thigh.'+side,23*phase)
                setr('shin.'+side,20*max(0,-phase))
                setr('foot.'+side,-9*phase)
                setr('upperArm.'+side,-21*phase)
                setr('forearm.'+side,-8*max(0,phase))
            setr('spine',3*wave,1);setr('head',-2*wave,1)
        elif f=='quadruped':
            for limb,offset in [('front',0),('hind',math.pi/2)]:
                for side,phaseoffset in [('L',0),('R',math.pi)]:
                    phase=math.sin(p+offset+phaseoffset)
                    setr(limb+'Upper.'+side,18*phase)
                    setr(limb+'Lower.'+side,22*max(0,-phase))
                    setr(limb+'Foot.'+side,-10*phase)
            setr('head',3*math.sin(2*p));setr('tail',7*wave,1)
        else:
            for side,sign in [('L',1),('R',-1)]:
                phase=sign*wave
                setr('legUpper.'+side,25*phase)
                setr('legLower.'+side,25*max(0,-phase))
                setr('legFoot.'+side,-10*phase)
            setr('head',6*math.sin(2*p));setr('neck',-4*math.sin(2*p))
    elif clip=='work':
        setr('upperArm.R',-65*cyc);setr('forearm.R',-35*cyc);setr('spine',8*cyc);setr('head',-5*cyc)
    elif clip=='graze':
        setr('neck',31*cyc);setr('head',34*cyc);setr('tail',7*wave,1)
    elif clip=='peck':
        pulse=max(0,math.sin(2*p))**3
        setr('neck',26*pulse);setr('head',38*pulse);setr('wing.L',5*pulse,2);setr('wing.R',-5*pulse,2)
    else:raise ValueError(clip)
    return r
