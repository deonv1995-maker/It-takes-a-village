"""Isolated natural-motion candidate derived from approved NPC meshes and skins.

The two-bone leg solver uses a three-dimensional ankle goal and forward knee
plane. All original topology, textures, joint names and bind weights remain.
The hand rest mesh is gently curved only below the palm, not re-rigged.
"""
import hashlib,json,math,copy
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from build_animation import ROOT,read_glb,accessor,encode
from build_npc_individuality import replace_views
from pilot_gait import walk_parameters,ankle_target
from types import SimpleNamespace

OUT=ROOT/'art/npc-relaxed';PACKS=['npc-individuality','npc-ages']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def unit(v):return v/max(np.linalg.norm(v),1e-12)
def axis(i,deg):
    a=np.zeros(3);a[i]=math.radians(deg);return R.from_rotvec(a)
def rotate_between(v,w):
    a,b=unit(v),unit(w);cross=np.cross(a,b);dot=np.clip(np.dot(a,b),-1,1)
    return R.from_rotvec(unit(cross)*math.atan2(np.linalg.norm(cross),dot)) if np.linalg.norm(cross)>1e-10 else R.identity()

def joint_pose(a,gender,height,age,profile,clip,t):
    phase=2*math.pi*t;walking=clip=='walk'
    female=gender=='female'
    gait=walk_parameters(SimpleNamespace(height=height,female=female))
    if profile:
        for key in ('stride','lift','drop'):gait[key]*=profile['lift' if key=='lift' else 'step']
    swing=profile['armSwing'] if profile else 1.
    # Subtle left/right weight transfer with ankle goals fixed to the ground.
    shift=height*(.009*math.sin(phase) if walking else .004*math.sin(phase+.6))
    drop=gait['drop']-.006*height-.004*height*math.cos(2*phase) if walking else .001*height+.002*height*math.sin(phase)
    pelvis=np.asarray(a['pelvis'])+[shift,-drop,0]
    r={};translation={'pelvis':pelvis}
    rig=SimpleNamespace(anchors=a,height=height,female=female)
    for side in ('L','R'):
        hip,knee,ankle=(np.asarray(a[n+'.'+side]) for n in ('hip','knee','ankle'))
        sign=np.sign(hip[0]);u=t+(0 if side=='L' else .5);p=2*math.pi*u
        target,stance=ankle_target(rig,side,t,gait) if walking else (ankle[1:3],True)
        # Remove most of the old splayed stance while retaining boot clearance.
        # Keep the foot target at the authored height and sagittal position.
        goal=np.array([sign*(abs(hip[0])+.012*height),target[0],target[1]])
        H=hip+np.array([shift,-drop,0]);v=knee-hip;w=ankle-knee
        L1,L2=np.linalg.norm(v),np.linalg.norm(w)
        direction=unit(goal-H);d=np.clip(np.linalg.norm(goal-H),abs(L1-L2)+1e-6,L1+L2-1e-6)
        along=(L1*L1-L2*L2+d*d)/(2*d)
        # The knee bends towards +Z (not sideways), across both LODs.
        forward=np.array([0.,0.,1.]);plane=unit(forward-np.dot(forward,direction)*direction)
        K=H+along*direction+math.sqrt(max(0,L1*L1-along*along))*plane
        actual=H+d*direction
        thigh=rotate_between(v,K-H);shin=rotate_between(w,actual-K)
        r['thigh.'+side]=thigh.as_quat()
        r['shin.'+side]=(thigh.inv()*shin).as_quat()
        toe=0 if stance or not walking else -4*math.sin(math.pi*((u%1-gait['stance'])/(1-gait['stance'])))**2
        foot=axis(1,sign*3)*axis(0,toe)
        r['foot.'+side]=(shin.inv()*foot).as_quat()
        # Relaxed upper arms, delayed elbow action and a gently flexed wrist.
        # Rotations are in the canonical joint coordinate basis (+Y up).
        adduct=(10 if female else 14)
        arm_ease=(10.5*swing*math.cos(p+.15)) if walking else 1.4*math.sin(p)
        shoulder=axis(2,-sign*(adduct+1.4*math.sin(p+.3)))*axis(0,6+arm_ease)
        elbow=axis(0,-9-(5.5*swing*(1+math.cos(p-.35)) if walking else 1.8*math.cos(p)))
        hand=axis(0,-4+2.3*math.sin(p-.6))*axis(2,-sign*2.3)*axis(1,sign*5)
        r['upperArm.'+side]=shoulder.as_quat();r['forearm.'+side]=elbow.as_quat();r['hand.'+side]=hand.as_quat()
    r['spine']=(axis(2,1.4*math.sin(phase)) * axis(1,3.1*swing*math.cos(phase) if walking else .8*math.sin(phase)) * axis(0,-2.3 if walking else -0.5)).as_quat()
    r['neck']=(axis(0,1.4)*axis(2,-.8*math.sin(phase))).as_quat()
    r['head']=(axis(1,-2.1*swing*math.cos(phase) if walking else 1.6*math.sin(phase+.4))*axis(2,-.6*math.sin(phase))).as_quat()
    return r,translation

def curl_hands(p,n,uv,a,h):
    # Restrict to exposed skin below palm and close to the correct hand.
    q=p.copy();norm=n.copy();skin=(uv[:,0]<.5)&(uv[:,1]<.5)
    for side in ('L','R'):
        palm=np.array(a['palm.'+side]);wrist=np.array(a['wrist.'+side])
        mask=skin&(np.abs(p[:,0]-palm[0])<h*.052)&(np.abs(p[:,2]-palm[2])<h*.065)&(p[:,1]<palm[1])&(p[:,1]>palm[1]-.095*h)
        def warp(v):
            x=v.copy();u=np.clip((palm[1]-v[:,1])/(h*.052),0,1)
            x[:,0]=palm[0]+(v[:,0]-palm[0])*(1-.14*u*u)
            x[:,1]+=h*.007*u*u;x[:,2]+=h*.018*u*u
            return x
        v=p[mask];q[mask]=warp(v);eps=1e-5
        J=np.stack([(warp(v+np.eye(3)[i]*eps)-warp(v-np.eye(3)[i]*eps))/(2*eps) for i in range(3)],axis=2)
        if len(v):
            nn=np.linalg.solve(J.transpose(0,2,1),n[mask,:,None]).squeeze(-1);norm[mask]=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
    return q,norm

def derive(source,target,a,profile,clips):
    d,b=read_glb(source);p=d['meshes'][0]['primitives'][0];at=p['attributes']
    pos=accessor(d,b,at['POSITION']).copy();norm=accessor(d,b,at['NORMAL']).copy();uv=accessor(d,b,at['TEXCOORD_0'])
    q,n=curl_hands(pos,norm,uv,a['anchors'],a['height'])
    b=replace_views(d,b,{at['POSITION']:q.astype('<f4'),at['NORMAL']:n.astype('<f4')})
    # Existing animation accessors stay valid; new tracks are appended.
    def append(values,typ):
        values=np.asarray(values,dtype='<f4');b.extend(bytes(-len(b)%4));off=len(b);b.extend(values.tobytes())
        d['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':values.nbytes})
        d['accessors'].append({'bufferView':len(d['bufferViews'])-1,'componentType':5126,'count':len(values),'type':typ})
        return len(d['accessors'])-1
    names={v['name']:i for i,v in enumerate(d['nodes'])}
    for clip in d['animations']:
        c=clip['name'];ta=clip['samplers'][0]['input'];times=accessor(d,b,ta).copy().ravel()
        frames=[joint_pose(a['anchors'],a['gender'],a['height'],a.get('age'),profile,c,float(t/times[-1])) for t in times]
        # Keep the authoring apron morph channel and replace all old TRS tracks.
        tracks=[(ch,clip['samplers'][ch['sampler']]) for ch in clip['channels'] if ch['target']['path']=='weights']
        clip['channels']=[];clip['samplers']=[]
        for ch,sampler in tracks:
            ch=copy.deepcopy(ch);ch['sampler']=len(clip['samplers']);clip['channels'].append(ch);clip['samplers'].append(sampler)
        for j,typ,component in [(0,'rotation','VEC4'),(1,'translation','VEC3')]:
            for name in frames[0][j]:
                values=np.asarray([f[j][name] for f in frames],dtype='<f4');values[-1]=values[0]
                # Avoid sign discontinuity in quaternion tracks.
                if j==0:
                    for i in range(1,len(values)):
                        if np.dot(values[i-1],values[i])<0:values[i]*=-1
                clip['channels'].append({'sampler':len(clip['samplers']),'target':{'node':names[name],'path':typ}})
                clip['samplers'].append({'input':ta,'output':append(values,component),'interpolation':'LINEAR'})
    d['asset']['generator']='ITAV Alpha 11E.10 relaxed NPC movement'
    target.write_bytes(encode(d,b))

def main():
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    m={'version':'11E.10','assets':{}}
    for pack in PACKS:
        packroot=ROOT/'art'/pack;src=json.loads((packroot/'manifest.json').read_text())
        profiles=json.loads((packroot/'recipes.json').read_text()).get('profiles',{})
        for key,a in src['assets'].items():
            clips=src['clips'].get(key,src['clips']);lods=[]
            for i,l in enumerate(a['lods']):
                p=ROOT/l['path'];assert sha(p)==l['sha256'];target=OUT/'models'/p.name
                derive(p,target,a,profiles.get(a.get('age')),clips)
                lods.append({**l,'path':str(target.relative_to(ROOT)),'source':l['path'],'sourceSha256':l['sha256'],'sha256':sha(target),'bytes':target.stat().st_size})
            m['assets'][key]={**a,'lods':lods,'clips':clips}
            print('Relaxed',key,flush=True)
    (OUT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
if __name__=='__main__':main()
