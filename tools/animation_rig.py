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
        if family=='first-person':
            add('forearm',None,'elbow','wrist')
            add('wrist','forearm','wrist','grip')
            add('grip','wrist','grip','palm')
        elif family=='humanoid':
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
                        # Paws use the distal lower-leg anchor where hoof rigs have an ankle.
                        ankle=p+'ankle' if p+'ankle' in a else p+'lower'
                        add(limb+'Lower.'+side,limb+'Upper.'+side,p+'joint',ankle)
                        add(limb+'Foot.'+side,limb+'Lower.'+side,ankle,p+'contact')
                else:
                    p=f'leg.{side}.'
                    add('legUpper.'+side,'body',p+'root',p+'joint')
                    add('legLower.'+side,'legUpper.'+side,p+'joint',p+'ankle')
                    add('legFoot.'+side,'legLower.'+side,p+'ankle',p+'contact')
                    add('wing.'+side,'body',f'wing.{side}.root',f'wing.{side}.tip')
    def component_masks(self, points, triangles):
        """Classify separate authored surfaces before assigning nearby joint weights."""
        parents=np.arange(len(points))
        def root(i):
            while i!=parents[i]:
                parents[i]=parents[parents[i]]
                i=parents[i]
            return i
        for x,y,z in triangles:
            for j in (y,z):
                parents[root(j)]=root(x)
        groups={}
        for i in range(len(points)):
            groups.setdefault(root(i),[]).append(i)
        tags=np.full(len(points),'',dtype='U8')
        for indices in groups.values():
            part=points[indices]
            low=part.min(axis=0)
            high=part.max(axis=0)
            if self.family=='quadruped':
                # Separate tail strands can fall between the hind legs.
                if high[2]<self.anchors['tail'][2]*.78 and low[2]<self.anchors['tail'][2]:
                    tags[indices]='tail'
                elif low[2]<0<high[2] and low[0]<0<high[0]:
                    tags[indices]='torso'
            if self.family=='humanoid':
                if low[0]<0<high[0] and low[1]<self.anchors['spine'][1]<high[1]:
                    tags[indices]='torso'
                elif (abs(part[:,0]).max()>self.anchors['shoulder.R'][0]*1.08
                      and low[1]>self.anchors['pelvis'][1]*.67):
                    tags[indices]='arm'
        return tags

    def weights(self,points,triangles):
        """Region-restricted segment weights. Reserve root for global motion only.
        Soft hand/forearm and limb transitions; no cross-body limb contamination.
        """
        n=len(points); ji=np.zeros((n,4),dtype='<u2'); wt=np.zeros((n,4),dtype='<f4');a=self.anchors
        if self.family=='first-person':
            # Keep the closed fingers and the tool rigid together. Blend only at the cuff.
            u=np.clip((points[:,2]-a['wrist'][2]+.043)/.07,0,1)
            w=u*u*(3-2*u)
            ji[:,0]=self.lookup['forearm']
            ji[:,1]=self.lookup['wrist']
            wt[:,0]=1-w
            wt[:,1]=w
            return ji,wt
        tags=self.component_masks(points,triangles)
        for i,p in enumerate(points):
            x,y,z=p;side='L' if x<0 else 'R';suffix='.'+side
            if self.family=='humanoid':
                sh=abs(a['shoulder'+suffix][0]); wrist=abs(a['wrist'+suffix][0])
                if y > a['neck'][1]-.015*self.height:
                    names=['head','neck']
                elif tags[i]=='arm':
                    names=[k+suffix for k in ('upperArm','forearm','hand')]+['spine']
                elif y<a['pelvis'][1]*.94 and abs(x)<wrist*.72:
                    names=[k+suffix for k in ('thigh','shin','foot')]+['pelvis']
                else:names=['pelvis','spine','neck']
            else:
                spine=a['spine'];head=a['head'];neck=a['neck'];tail=a['tail']
                if tags[i]=='tail':names=['tail']
                elif tags[i]=='torso':names=['body']
                elif z>neck[2]*.83 and y>spine[1]*.80: names=['neck','head','body']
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
    if f=='first-person':
        if clip=='carry':
            setr('forearm',3.4*wave,1)
            setr('wrist',2.7*math.sin(2*p),0)
        elif clip=='raise':
            setr('forearm',23*cyc,1)
            setr('wrist',-16*cyc,1)
        elif clip in ('chop','strike'):
            # Deliberate wind-up, quick downstroke, restrained recoil, slower reset.
            def curve(keys):
                for (a,start),(b,end) in zip(keys,keys[1:]):
                    if t<=b:
                        u=(t-a)/(b-a)
                        return start+(end-start)*u*u*(3-2*u)
                return keys[-1][1]
            scale=.84 if clip=='chop' else .69
            swing=curve([(0,0),(.34,16),(.55,-28),(.62,-23),(.71,-25),(1,0)])
            flex=curve([(0,0),(.37,7),(.56,-22),(.64,-14),(.72,-16),(1,0)])
            setr('forearm',swing*scale,1)
            setr('wrist',flex*scale,1)
        else:raise ValueError(clip)
    elif clip=='wave':
        setr('upperArm.R',116*cyc,2)
        setr('forearm.R',(55+19*math.sin(4*p))*cyc,2)
        setr('hand.R',13*math.sin(4*p)*cyc,2)
        setr('head',-8*cyc,1)
    elif clip=='alert':
        setr('neck',-9*cyc)
        setr('head',27*wave*cyc,1)
        setr('tail',12*math.sin(2*p),1)
    elif clip=='idle':
        setr('spine' if f=='humanoid' else 'body',1.3*wave,2)
        setr('head',3*wave,1);setr('tail',5*wave,1)
    elif clip in ('walk','trot'):
        if f=='humanoid':
            for side,sign in [('L',1),('R',-1)]:
                phase=sign*wave
                lift=max(0,-sign*math.cos(p))**2
                setr('thigh.'+side,18*phase-12*lift)
                setr('shin.'+side,28*lift)
                setr('foot.'+side,-16*phase-13*lift)
                setr('upperArm.'+side,-21*phase)
                setr('forearm.'+side,-8*max(0,phase))
            setr('spine',3*wave,1);setr('head',-2*wave,1)
        elif f=='quadruped':
            # Trot on diagonal pairs. Walk with staggered hoof contacts.
            trotting=clip=='trot'
            for limb,offset in [('front',0),('hind',math.pi if trotting else math.pi/2)]:
                for side,phaseoffset in [('L',0),('R',math.pi)]:
                    angle=p+offset+phaseoffset
                    lift=max(0,-math.cos(angle))**2
                    stride=(22 if trotting else 15)*math.sin(angle)
                    bend=(31 if trotting else 22)*lift
                    setr(limb+'Upper.'+side,stride-bend*.53)
                    setr(limb+'Lower.'+side,bend)
                    setr(limb+'Foot.'+side,-stride-bend*.47)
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
