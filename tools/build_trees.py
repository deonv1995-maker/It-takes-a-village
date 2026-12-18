"""Deterministic, engine-independent tree mesh authoring.
Run from the repository root: python tools/build_trees.py
Dependencies: numpy, Pillow. Units: metres. Coordinate system: Y-up.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import math, random, struct, json, hashlib

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/trees'; (OUT/'textures').mkdir(exist_ok=True); (OUT/'models').mkdir(exist_ok=True)
SPECIES={
'oak': dict(name='Mature oak',height=12.8,radius=.84,arms=12,spread=5.0,seed=91,bark=(112,78,44),foliage=0,shape='oak',cutoff=.83),
'birch': dict(name='Silver birch',height=14.2,radius=.38,arms=15,spread=3.0,seed=202,bark=(211,199,174),foliage=1,shape='birch',cutoff=.83),
'pine': dict(name='Scots pine',height=16.5,radius=.48,arms=19,spread=4.0,seed=321,bark=(132,77,42),foliage=2,shape='pine',cutoff=.83)
}
LOD=[dict(sides=10,root=7,secondary=3,cards=20),dict(sides=6,root=4,secondary=2,cards=9)]
def unit(v):
 v=np.array(v,dtype=float); return v/max(1e-9,np.linalg.norm(v))
def vec(x,y,z): return np.array([x,y,z],dtype=float)
def val(rng,a,b):return rng.uniform(a,b)
def weighted(a,b,f):return a*(1-f)+b*f
class Mesh:
 def __init__(self): self.p=[];self.n=[];self.uv=[];self.c=[];self.i=[]
 def vert(self,p,n,uv,c):
  i=len(self.p);self.p.append(p.tolist());self.n.append(n.tolist());self.uv.append(uv);self.c.append(c);return i
 def tri(self,a,b,c):self.i.extend([a,b,c])
 def arrays(self):
  return (np.array(self.p,'<f4'),np.array(self.n,'<f4'),np.array(self.uv,'<f4'),np.array(self.c,'<f4'),np.array(self.i,'<u2'))
def tube(mesh, pts, radii, sides, rng, bark_kind):
 start=len(mesh.p); total=0
 # preserve a consistent angular phase along the tube
 phase=val(rng,0,math.tau)
 tile_u=max(1,round(2*math.pi*radii[0]/1.7))
 offset_v=val(rng,0,1)
 rough=[val(rng,.83,1.15) for j in range(sides)]
 for k,p in enumerate(pts):
  tangent=unit(pts[min(k+1,len(pts)-1)]-pts[max(0,k-1)])
  ref=vec(0,0,1) if abs(np.dot(tangent,vec(0,0,1)))<.9 else vec(1,0,0)
  u=unit(np.cross(tangent,ref));v=unit(np.cross(tangent,u))
  if k: total+=np.linalg.norm(pts[k]-pts[k-1])
  for j in range(sides+1):
   a=math.tau*j/sides+phase+k*.12
   n=math.cos(a)*u+math.sin(a)*v
   ridge=rough[j%sides]
   color=[.82+0.18*ridge]*3
   if k==0 and p[1]<.2 and bark_kind!='birch':color=[.8,.9,.65]
   mesh.vert(p+n*radii[k]*ridge,n,[j/sides*tile_u,offset_v+total*.68],color)
 for k in range(len(pts)-1):
  for j in range(sides):
   a=start+k*(sides+1)+j;b=a+1;c=a+sides+1;d=c+1
   mesh.tri(a,b,c);mesh.tri(b,d,c)
 # cap the end, with end normal
 t=unit(pts[-1]-pts[-2]);cap=mesh.vert(pts[-1],t,[.5,.5],[.80,.80,.80])
 for j in range(sides):mesh.tri(start+(len(pts)-1)*(sides+1)+j,start+(len(pts)-1)*(sides+1)+j+1,cap)
def card(mesh,center,size,normal,rng,tint,shape):
 n=unit(normal);axis=vec(0,1,0) if abs(n[1])<.9 else vec(0,0,1)
 u=unit(np.cross(axis,n));v=unit(np.cross(n,u))
 a=val(rng,-math.pi,math.pi)
 u,v=u*math.cos(a)+v*math.sin(a),-u*math.sin(a)+v*math.cos(a)
 w=size*.5;h=size*(.5 if shape!='pine' else .37)
 idx=len(mesh.p)
 for p,uv in [(-u*w-v*h,[0,1]),(u*w-v*h,[1,1]),(u*w+v*h,[1,0]),(-u*w+v*h,[0,0])]:mesh.vert(center+p,n,uv,tint)
 mesh.tri(idx,idx+1,idx+2);mesh.tri(idx,idx+2,idx+3)
def cluster(mesh,center,scale,cards,rng,shape,base_y):
 for k in range(cards):
  theta=val(rng,0,math.tau);rad=math.sqrt(val(rng,0,1))*scale
  offset=vec(math.cos(theta)*rad,val(rng,-.55,.63)*scale,math.sin(theta)*rad)
  if shape=='pine':offset[1]*=.43
  normal=unit(vec(val(rng,-1,1),val(rng,.28,1) if shape=='pine' else val(rng,-.5,1),val(rng,-1,1)))
  s=scale*val(rng,.76,1.46)
  shade=val(rng,.78,1.08);light=.80+.2*min(1,base_y/15)
  tint=[min(1,shade*light),min(1,shade*light*1.06),min(1,shade*light*.91)]
  card(mesh,center+offset,s,normal,rng,tint,shape)
def create(name,cfg,lod):
 # Geometry and foliage streams use separate seeds; lower detail retains primary branch structure.
 shape=cfg['shape']; h=cfg['height']; rad=cfg['radius']; spread=cfg['spread']; trunk=Mesh(); leaves=Mesh()
 rng=random.Random(cfg['seed']); mesh_rng=random.Random(cfg['seed']+700); foliage_rng=random.Random(cfg['seed']+1000)
 opt=LOD[lod]; n=opt['sides']
 lean=vec(val(rng,-.8,.8),0,val(rng,-.8,.8))
 main=[]
 for i in range(10):
  f=i/9
  main.append(vec(math.sin(i*.95)*rad*(1.15 if shape=='oak' else .64)+lean[0]*f,h*f,math.cos(i*.78)*rad*(.85 if shape=='oak' else .45)+lean[2]*f))
 main[0]=vec(0,0,0)
 radii=[rad*(1.4 if i==0 else .95*(1-i/9)**.73+.03) for i in range(10)]
 tube(trunk,main,radii,n,mesh_rng,shape)
 # radial roots, taper into the soil; origin sits at soil level
 rootplan=random.Random(cfg['seed']+99)
 for j in range(7):
  a=j*math.tau/7+val(rootplan,-.25,.25);d=vec(math.cos(a),0,math.sin(a)); l=rad*val(rootplan,2.1,3.5)
  if j<opt['root']:
   tube(trunk,[d*rad*.35+vec(0,rad*.76,0),d*rad*1.15+vec(0,.14,0),d*l*.74+vec(0,-.03,0),d*l+vec(0,-.32,0)],[rad*.51,rad*.31,rad*.18,.015],max(5,n-3),mesh_rng,shape)
 def mainat(f):
  u=f*9;i=min(8,int(u));return weighted(main[i],main[i+1],u-i)
 for j in range(cfg['arms']):
  t=j/(cfg['arms']-1)
  f=({'oak':.27,'birch':.31,'pine':.34}[shape])+t*({'oak':.53,'birch':.60,'pine':.59}[shape])+val(rng,-.022,.022)
  a=j*2.399963+val(rng,-.45,.45);d=vec(math.cos(a),0,math.sin(a));skew=vec(-d[2],0,d[0])
  base=mainat(f)
  if shape=='oak':l=spread*(.57+.54*math.sin(math.pi*t))*val(rng,.85,1.15);rise=h*(.19+.07*(1-t))
  elif shape=='birch':l=spread*(1-.56*t)*val(rng,.8,1.12);rise=h*.10
  else:l=spread*(1-.70*t)*val(rng,.88,1.14);rise=h*val(rng,.035,.065)
  side=val(rng,-.22,.22)
  points=[base,base+d*l*.26+vec(0,rise*.20,0),base+d*l*.62+skew*l*side+vec(0,rise*.51,0),base+d*l+skew*l*side+vec(0,rise,0)]
  r=rad*({'oak':.48,'birch':.31,'pine':.27}[shape])*(1-.64*t)
  tube(trunk,points,[r,r*.76,r*.43,r*.07],max(5,n-2),mesh_rng,shape)
  for k in range(3):
   frac=.40+k*.24;u=frac*3;s=min(2,int(u));b=weighted(points[s],points[s+1],u-s)
   turn=(-1 if k%2 else 1)*val(rng,.39,1.00)
   dd=unit(d+skew*turn);length=l*val(rng,.24,.41)
   bend=vec(0,length*({'oak':.75,'birch':.26,'pine':.12}[shape]),0)
   e=b+dd*length+bend
   mid=weighted(b,e,.55)+vec(0,.08*length,0)
   if k<opt['secondary']:
    tube(trunk,[b,mid,e],[r*.48,r*.24,r*.045],max(4,n-4),mesh_rng,shape)
   sc=({'oak':1.70,'birch':1.02,'pine':1.25}[shape])*val(foliage_rng,.83,1.18)*(1-.27*t)
   # retain major foliage masses in both levels; cards reduce with distance
   cluster(leaves,e,sc,opt['cards'],random.Random(cfg['seed']*10000+j*100+k*10),shape,e[1])
   if lod==0:cluster(leaves,weighted(mid,e,.5),sc*.86,12,random.Random(cfg['seed']*10000+j*100+k*10+1),shape,e[1])
  sc=({'oak':2.00,'birch':1.20,'pine':1.30}[shape])*(1-.30*t)
  cluster(leaves,points[-1],sc,opt['cards']+4,random.Random(cfg['seed']*10000+j*100+80),shape,points[-1][1])
 # top crown, no spherical solid blobs
 for j in range(8):
  a=j*2.4; s=({'oak':1.8,'birch':1.0,'pine':.9}[shape])*(1-j*.05)
  c=mainat(.78+j*.025)+vec(math.cos(a)*s*.8,s*.15,math.sin(a)*s*.8)
  cluster(leaves,c,s,opt['cards'],random.Random(cfg['seed']*10000+9000+j),shape,c[1])
 return trunk,leaves

def repeat_edges(img,width=18):
 # Blend corresponding edge pixels into a shared value at the boundary.
 # This is technical texture conditioning for repeated UVs, not a new source image.
 pixels=np.asarray(img,dtype=np.float32).copy()
 for axis in (0,1):
  a=np.moveaxis(pixels,axis,0); n=len(a)
  for q in range(width):
   t=(1-q/width)**2*.5
   left=a[q].copy();right=a[n-1-q].copy()
   a[q]=left*(1-t)+right*t;a[n-1-q]=right*(1-t)+left*t
 return Image.fromarray(np.clip(pixels,0,255).astype(np.uint8))
def textures():
 src=Image.open(OUT/'source/foliage-atlas.png').convert('RGBA');w,h=src.size
 bark=Image.open(OUT/'source/bark-atlas.png').convert('RGB');bw,bh=bark.size
 for key,cfg in SPECIES.items():
  i=cfg['foliage']
  im=src.crop((round(w*i/3),0,round(w*(i+1)/3),h)).resize((512,512),Image.Resampling.LANCZOS)
  im.save(OUT/'textures'/f'{key}-foliage.png',optimize=True)
  tile=bark.crop((round(bw*i/3)+6,6,round(bw*(i+1)/3)-6,bh-6)).resize((512,512),Image.Resampling.LANCZOS)
  repeat_edges(tile).save(OUT/'textures'/f'{key}-bark.jpg',quality=88,optimize=True,subsampling=0)

def glb(name,cfg,meshes,lod):
 assert all(len(m.p)<65536 for m in meshes), 'Mesh exceeds 16-bit index limit'
 binbuf=bytearray();views=[];acc=[]
 def blob(data,target=None):
  while len(binbuf)%4:binbuf.append(0)
  off=len(binbuf);binbuf.extend(data);v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
  if target:v['target']=target
  views.append(v);return len(views)-1
 def accessor(a,typ,component,target):
  v=blob(a.tobytes(),target);d={'bufferView':v,'componentType':component,'count':len(a),'type':typ}
  if typ=='VEC3' and target==34962:d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  acc.append(d);return len(acc)-1
 primitives=[]
 for m,mat in zip(meshes,[0,1]):
  p,n,uv,c,idx=m.arrays()
  primitives.append({'attributes':{'POSITION':accessor(p,'VEC3',5126,34962),'NORMAL':accessor(n,'VEC3',5126,34962),'TEXCOORD_0':accessor(uv,'VEC2',5126,34962),'COLOR_0':accessor(c,'VEC3',5126,34962)},'indices':accessor(idx,'SCALAR',5123,34963),'material':mat,'mode':4})
 imgs=[]
 for t,extension,mime in [('bark','jpg','image/jpeg'),('foliage','png','image/png')]:
  raw=(OUT/'textures'/f'{name}-{t}.{extension}').read_bytes();imgs.append({'bufferView':blob(raw),'mimeType':mime,'name':f'{name}-{t}'})
 materials=[{'name':'Bark','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.92}},
 {'name':'Foliage cutout','doubleSided':True,'alphaMode':'MASK','alphaCutoff':cfg['cutoff'],'pbrMetallicRoughness':{'baseColorTexture':{'index':1},'metallicFactor':0,'roughnessFactor':.92}}]
 d={'asset':{'version':'2.0','generator':'It Takes a Village tree authoring kit v2'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':f'{name}_LOD{lod}'}],'meshes':[{'primitives':primitives}],'materials':materials,'textures':[{'source':0,'sampler':0},{'source':1,'sampler':1}],'samplers':[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729},{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],'images':imgs,'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(binbuf)}]}
 j=json.dumps(d,separators=(',',':')).encode();j+=b' '*((-len(j))%4);binbuf+=b'\0'*((-len(binbuf))%4)
 data=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binbuf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binbuf),b'BIN\0')+binbuf
 path=OUT/'models'/f'{name}-lod{lod}.glb';path.write_bytes(data)
 return {'path':str(path.relative_to(ROOT)),'triangles':sum(len(m.i)//3 for m in meshes),'vertices':sum(len(m.p) for m in meshes),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def main():
 textures(); manifest={'version':2,'units':'metres','upAxis':'Y','lodPolicy':'Distance thresholds provisional; choose after browser profiling.','trees':{}}
 for name,cfg in SPECIES.items():
  manifest['trees'][name]={'label':cfg['name'],'nominalHeight':cfg['height'],'colliderHint':{'type':'trunk-cylinder','radius':cfg['radius'],'height':cfg['height']*.52},'lods':[glb(name,cfg,create(name,cfg,lod),lod) for lod in range(2)]}
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
