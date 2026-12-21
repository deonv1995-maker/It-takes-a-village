"""Isolated age-specific anatomical candidates, using pinned approved adult sources.

Landmark-aligned shape profiles change segment lengths, head proportions, torso
breadth and posture non-uniformly. The same continuous mapping transforms all
clothing and anatomical surfaces, their anchors and normals. Source skin weights
are retained on the corresponding topology, then animation binds to new joints.
"""
import copy,io,json,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from build_animation import ROOT,read_glb,accessor,encode,derive
from build_npc_individuality import replace_views
from build_npc_pilot import MASTER,ROLES,sha,normalized
from pilot_rig import PilotRig,smooth
from pilot_gait import pose,walk_parameters
OUT=ROOT/'art/npc-ages'

def bell(x,c,r):return np.exp(-((x-c)/r)**2)

class Shape:
    def __init__(self,master,profile,stature,age=None):
        self.m=master;self.p=profile;self.h=stature;self.age=age
        knots=profile['sourceY']
        self.y=PchipInterpolator(knots,profile['targetY'])
        self.width=PchipInterpolator(knots,profile['width'])
        self.depth=PchipInterpolator(knots,profile['depth'])
    def __call__(self,pts):
        p=np.asarray(pts,dtype=float)/self.m['height'];x,y,z=p.T
        eye=np.asarray(self.m['anchors']['eyes'])/self.m['height'];head=np.asarray(self.m['anchors']['head'])/self.m['height']
        # Facial sculpt: the chin/jaw and nose are separate local changes, not
        # a global head scale. The deformation also follows lips and eyebrows.
        jaw=bell(y,head[1]-.025,.030)*smooth(.86,.89,y)*(1-smooth(.052,.07,np.abs(x)))
        nose=bell(x,0,.016)*bell(y,eye[1]-.017,.022)*smooth(head[2]+.025,head[2]+.055,z)
        face_z=z+(z-head[2])*(self.p['nose']-1)*nose
        taper=1+(self.p['jaw']-1)*jaw
        Y=self.y(y);X=x*self.width(y)*taper;Z=face_z*self.depth(y)+self.p['lean']*smooth(.56,.94,y)**2
        # Child: rounder cheeks and substantially shorter, softer lower facial
        # features. Preserve the eye socket/eye relationship through the same
        # continuous warp on all surface meshes and anchors.
        if self.age=='child':
            frontal=smooth(head[2]+.013,head[2]+.054,z)
            cheek=bell(np.abs(x),.024,.023)*bell(y,eye[1]-.020,.033)
            X+=X*.075*cheek;Z+=.006*frontal*cheek
            Y+=.008*frontal*bell(y,eye[1]-.040,.030)
            eyezone=bell(np.abs(x),.021,.016)*bell(y,eye[1],.013)*frontal
            X+=np.sign(x)*(np.abs(x)-.021)*.11*eyezone*smooth(.005,.014,np.abs(x))
            Y+=(y-eye[1])*.15*eyezone
        elif self.age=='elder':
            frontal=smooth(head[2]+.02,head[2]+.06,z)
            jowl=bell(np.abs(x),.030,.020)*bell(y,eye[1]-.044,.022)
            X+=X*.13*jowl;Y-=.009*jowl*frontal
            Z-=.006*frontal*bell(np.abs(x),.027,.021)*bell(y,eye[1]-.011,.010)
            Z+=.004*frontal*bell(np.abs(x),.033,.022)*bell(y,eye[1]-.040,.019)
        # Broad arms retain relative widths; only head/core receive the large
        # child skull enlargement, not an accidental enlargement of the hands.
        return np.column_stack((X,Y,Z))*self.h
    def normals(self,p,n):
        eps=.00003
        j=np.stack([(self(p+np.eye(3)[i]*eps)-self(p-np.eye(3)[i]*eps))/(2*eps) for i in range(3)],axis=2)
        assert np.min(np.linalg.det(j))>0.05
        return normalized(np.linalg.solve(j.transpose(0,2,1),n[:,:,None]).squeeze(-1))
    def spec(self,key):
        a=copy.deepcopy(self.m);a['id']=key;a['height']=self.h
        a['anchors']={k:self(np.array([v]))[0].tolist() for k,v in self.m['anchors'].items()}
        return a

class AgeRig(PilotRig):
    """Same named skeleton, binding semantics and source vertex ordering."""
    def __init__(self,spec,family,master,source_points):
        super().__init__(spec,family);self.source=PilotRig(master,family);self.source_points=source_points
    def weights(self,points,triangles):
        self.source.set_surface_uv(self.uv);self.source.set_surface_colors(self.colors)
        return self.source.weights(self.source_points,triangles)
    def motion_clearance(self,points):
        offset=self.source.motion_clearance(self.source_points)
        return None if offset is None else offset*(self.height/self.source.height)

def gait(rig,clip,t,profile):
    # Age-specific edit of the common gait envelope; default player and
    # existing NPC locomotion continue using the unchanged default parameters.
    params=walk_parameters(rig)
    params['stride']*=profile['step'];params['lift']*=profile['lift'];params['drop']*=profile['step']
    return pose(rig,clip,t,parameters=params,arm_swing=profile['armSwing'])

def recolor_atlas(d,b,age,source,uv,triangles,master,payload=None):
    if age!='elder':return b,None
    im=d['images'][0];v=d['bufferViews'][im['bufferView']]
    if payload is None:
        image=Image.open(io.BytesIO(b[v['byteOffset']:v['byteOffset']+v['byteLength']])).convert('RGBA')
        # Preserve all other regions in the existing 1024 atlas; silver hair is
        # derived from the grayscale texture detail rather than a new flat swatch.
        a=np.asarray(image).copy();region=a[:256,512:768,:3].astype(float);l=region@np.array([.299,.587,.114]);l=np.clip(102+1.65*l,0,225)
        a[:256,512:768,:3]=np.stack((l*.98,l*.97,l*.93),axis=-1).astype('uint8')
        # Rasterise age detail in the existing skin UV tile. Both LODs use the
        # same 3D anatomical fields; no new external art, decals or shader pass.
        h=master['height'];p=source/h;eye=np.array(master['anchors']['eyes'])/h;head=np.array(master['anchors']['head'])/h
        skin=(uv[:,0]<.5)&(uv[:,1]<.5)&(p[:,1]>eye[1]-.075)&(p[:,2]>head[2]+.017)
        mask=np.zeros((512,512),dtype=np.float32)
        for f in triangles[np.all(skin[triangles],axis=1)]:
            t=uv[f]*1024
            lo=np.clip(np.floor(t.min(0)).astype(int),0,511);hi=np.clip(np.ceil(t.max(0)).astype(int),0,511)
            if np.any(hi<lo):continue
            x,y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
            w0=t[1]-t[0];w1=t[2]-t[0];det=w0[0]*w1[1]-w0[1]*w1[0]
            if abs(det)<1e-8:continue
            x0=x-t[0,0];y0=y-t[0,1]
            b1=(x0*w1[1]-y0*w1[0])/det;b2=(w0[0]*y0-w0[1]*x0)/det;b0=1-b1-b2
            valid=(b0>=-.01)&(b1>=-.01)&(b2>=-.01)
            xyz=b0[...,None]*p[f[0]]+b1[...,None]*p[f[1]]+b2[...,None]*p[f[2]]
            X=np.abs(xyz[...,0]);Y=xyz[...,1];Z=xyz[...,2]
            front=smooth(head[2]+.019,head[2]+.058,Z)
            # Thin, curved forehead folds and subtle under-eye/crow's-foot marks.
            lines=0.
            for k in (0.018,.026,.034):
                lines+=.15*bell(Y,eye[1]+k+.003*np.cos(X*80),.0014)*(1-smooth(.020,.045,X))
            for k in (-.011,-.017):
                lines+=.18*bell(Y,eye[1]+k+.004*((X-.022)/.020)**2,.0018)*bell(X,.026,.018)
            for k in (-.006,.001,.007):
                lines+=.15*bell(Y,eye[1]+k-.22*(X-.034),.0014)*bell(X,.042,.011)
            # Nasolabial creases, tapered before the corners of the mouth.
            lines+=.20*bell(X,.015+.35*np.maximum(0,eye[1]-.019-Y),.0025)*bell(Y,eye[1]-.034,.019)
            patch=mask[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
            np.maximum(patch,np.where(valid,np.clip(front*lines,0,.38),0),out=patch)
        skin_rgb=a[:512,:512,:3].astype(float)
        a[:512,:512,:3]=(skin_rgb*(1-mask[...,None]*np.array([.62,.82,1.]))).astype('uint8')
        result=io.BytesIO();Image.fromarray(a).save(result,format='PNG',optimize=True);payload=result.getvalue()
    out=bytearray()
    for i,view in enumerate(d['bufferViews']):
        raw=payload if i==im['bufferView'] else bytes(b[view['byteOffset']:view['byteOffset']+view['byteLength']])
        out.extend(bytes(-len(out)%4));view.update(byteOffset=len(out),byteLength=len(raw));out.extend(raw)
    return out,payload

def age_colors(colors,uv,source,master,role,age):
    c=colors.copy();u,v=uv.T;cloth=(u>.5)&(u<.75)&(v>.25)&(v<.5);skin=(u<.5)&(v<.5)
    if master['gender']=='female':
        apron=cloth&(c[:,0]>.45);base=cloth&~apron
        c[base]=np.array(role['cloth'])*np.clip(c[base,1:2]/.35,.75,1.1)
        c[apron]=np.array(role['accent'])*np.clip(c[apron,0:1]/.64,.78,1.15)
    else:
        tunic=cloth&(c[:,0]>.4);c[tunic]=np.array(role['cloth'])*np.clip(c[tunic,0:1]/.48,.76,1.1)
    if age=='elder':
        # Soft age shading follows facial landmarks, not polygons or UV seams.
        x,y,z=(source/master['height']).T;eye=np.array(master['anchors']['eyes'])/master['height'];head=np.array(master['anchors']['head'])/master['height']
        face=smooth(head[2]+.026,head[2]+.065,z)
        eye_bag=bell(np.abs(x),.027,.016)*bell(y,eye[1]-.010,.009)
        fold=bell(np.abs(x),.025+.37*np.maximum(0,eye[1]-y),.009)*bell(y,eye[1]-.034,.020)
        forehead=bell(y,eye[1]+.030,.006)*(1-smooth(.023,.044,np.abs(x)))
        mask=skin*face*(.27*eye_bag+.24*fold+.12*forehead)
        c*=1-mask[:,None]*np.array([.65,.88,1.])
    return c

def main():
    recipe=json.loads((OUT/'recipes.json').read_text());masters=json.loads((MASTER/'manifest.json').read_text())['assets'];roles=json.loads(ROLES.read_text())['models'];cfg=json.loads((ROOT/'art/animation/recipes.json').read_text())
    (OUT/'models').mkdir(exist_ok=True);out={'version':recipe['version'],'clips':{},'assets':{}}
    for key,r in recipe['assets'].items():
        role=roles[r['role']];master=masters[r['master']];profile=recipe['profiles'][r['age']];stature=r.get('stature',role['stature']);shape=Shape(master,profile,stature,r['age']);spec=shape.spec(key)
        clipcfg=copy.deepcopy(cfg);clipcfg['clips']['walk']['seconds']={'elder':1.55,'child':.98,'young-adult':1.2}[r['age']]
        clips={k:clipcfg['clips'][k] for k in ('idle','walk')};out['clips'][key]=clips
        lods=[];bounds=[];atlas=None
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            for i,l in enumerate(master['lods']):
                src=ROOT/l['path'];assert sha(src)==l['sha256'];d,b=read_glb(src);prim=d['meshes'][0]['primitives'][0];attrs=prim['attributes']
                pos=accessor(d,b,attrs['POSITION']).copy();norm=accessor(d,b,attrs['NORMAL']).copy();uv=accessor(d,b,attrs['TEXCOORD_0']).copy()
                q=shape(pos).astype('<f4');n=shape.normals(pos,norm).astype('<f4');bounds.append([q.min(0).tolist(),q.max(0).tolist()])
                b=replace_views(d,b,{attrs['POSITION']:q,attrs['NORMAL']:n});b,atlas=recolor_atlas(d,b,r['age'],pos,uv,accessor(d,b,prim['indices']).reshape(-1,3),master,atlas);d['nodes'][0]['name']=key
                static=Path(tmp)/f'{key}-lod{i}.glb';static.write_bytes(encode(d,b))
                target=OUT/'models'/f'{key}-lod{i}.glb'
                rig=lambda s,f:AgeRig(s,f,master,pos)
                record=derive(static,spec,'humanoid',['idle','walk'],clipcfg,target,rig_factory=rig,pose_fn=lambda rig,clip,t:gait(rig,clip,t,profile))
                gd,gb=read_glb(target);gp=gd['meshes'][0]['primitives'][0];c=accessor(gd,gb,gp['attributes']['COLOR_0'])
                recolored=age_colors(c,uv,pos,master,role,r['age']).astype('<f4');gb=replace_views(gd,gb,{gp['attributes']['COLOR_0']:recolored})
                gd['asset']['generator']='ITAV Alpha 11E.7c age pilot';target.write_bytes(encode(gd,gb))
                record.update(source=l['path'],sourceSha256=l['sha256'],sha256=sha(target),bytes=target.stat().st_size)
                lods.append(record)
        out['assets'][key]={'label':r['label'],'age':r['age'],'gender':master['gender'] if r['age']!='child' else 'neutral','master':r['master'],'height':stature,'anchors':spec['anchors'],'bounds':{'min':bounds[0][0],'max':bounds[0][1]},'lods':lods,'profile':r['age']}
        print(key,[l['triangles'] for l in lods],flush=True)
    (OUT/'manifest.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
