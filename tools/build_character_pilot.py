"""Alpha 11E: original medieval clothing over a CC0 anatomical base.

All source assets are pinned and stored compressed. Output is an isolated static
review pack; the stable character yard and animation source assets are untouched.
"""
import gzip,json,math,subprocess,tempfile,hashlib,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
from asset_geometry import Mesh,unit
from gltf_asset import write_glb
from garment_fit import clip_shell,extend_tunic,belt_mesh,extend_dress,fitted_apron
from hair_lod import split_crown
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/character-pilot';SRC=OUT/'source'
def read(name):return gzip.decompress((SRC/(name+'.gz')).read_bytes()).decode()
def obj(name):
 p=[];uv=[];groups=defaultdict(list);g='default'
 for line in read(name).splitlines():
  a=line.split()
  if not a:continue
  if a[0]=='v':p.append(tuple(map(float,a[1:4])))
  elif a[0]=='vt':uv.append(tuple(map(float,a[1:3])))
  elif a[0]=='g':g=a[1]
  elif a[0]=='f':
   f=[tuple(int(v)-1 if v else -1 for v in s.split('/')[:2]) for s in a[1:]]
   for i in range(1,len(f)-1):groups[g].append((f[0],f[i],f[i+1]))
 return np.array(p),np.array(uv),groups
def morph(p,name):
 p=p.copy()
 for l in read(name+'.target').splitlines():
  a=l.split()
  if len(a)==4 and a[0].isdigit():p[int(a[0])]+=np.asarray(a[1:],float)
 return p
def group_ids(faces):return sorted(set(i for f in faces for i,u in f))
def joint(p,groups,name):return p[group_ids(groups['joint-'+name])].mean(0)
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def make_atlas(gender,hair):
 im=Image.new('RGBA',(1024,1024),(255,255,255,255))
 regions={'skin':(0,0,512,512),'hair':(512,0,256,256),'eye':(768,0,128,128),'brow':(896,0,128,128),'cloth':(512,256,256,256),'leather':(768,256,256,256),'metal':(0,512,64,64)}
 for key,file in [('skin',gender+'-skin.jpg'),('hair',hair+'.png'),('eye','eyes.jpg'),('brow','brows.png')]:
  x,y,w,h=regions[key];im.paste(Image.open(SRC/file).convert('RGBA').resize((w,h)),(x,y))
 rng=np.random.default_rng(1105);y,x=np.mgrid[:256,:256]
 for name in ('cloth','leather'):
  if name=='cloth':v=225+10*np.sin(x*math.pi/2)+8*np.sin(y*math.pi/2)+rng.normal(0,5,x.shape)+6*np.sin((x+y)*.045)
  else:v=220+rng.normal(0,8,x.shape)+8*np.sin(x*.028+y*.061)+5*np.cos(x*.09-y*.06)
  v=np.clip(v,160,255).astype('uint8');im.paste(Image.fromarray(v).convert('RGBA'),regions[name][:2])
 im.paste((235,235,235,255),(0,512,64,576))
 file=OUT/(gender+'-atlas.png');im.save(file,optimize=True)
 def uv(name,u,v):
  x,y,w,h=regions[name];return ((x+1+np.clip(u,0,1)*(w-2))/1024,(y+1+(1-np.clip(v,0,1))*(h-2))/1024)
 return file,uv
def proxy(name,p):
 orig,uv,groups=obj(name+'.obj');lines=read(name+'.mhclo').splitlines();scale=np.ones(3);mapping=[];reading=False
 for l in lines:
  a=l.split()
  if not a or a[0]=='#':continue
  if a[0] in ('x_scale','y_scale','z_scale'):
   axis='xyz'.index(a[0][0]);scale[axis]=abs(p[int(a[1]),axis]-p[int(a[2]),axis])/float(a[3])
  elif a[0]=='verts':reading=True
  elif reading and a[0]!='material':
   try:
    if len(a)==1:mapping.append(p[int(a[0])])
    elif len(a)==9:mapping.append(np.asarray(a[3:6],float)@p[list(map(int,a[:3]))]+np.asarray(a[6:9],float)*scale)
    else:break
   except ValueError:break
 assert len(mapping)==len(orig),(name,len(mapping),len(orig))
 return np.array(mapping),uv,[f for ff in groups.values() for f in ff]
def normals(p,faces):
 n=np.zeros_like(p)
 for f in faces:
  ids=[i for i,u in f];a,b,c=p[ids];q=np.cross(b-a,c-a)
  for i in ids:n[i]+=q
 return np.asarray([unit(x) for x in n])
def build(gender,hair,stature,include_finger_anchors=False):
 base,tuv,groups=obj('base.obj')
 p=morph(base,'caucasian-'+gender+'-young');body=groups['body'];ids=group_ids(body)
 lo=p[ids].min(0);hi=p[ids].max(0);scale=stature/(hi[1]-lo[1]);ground=lo[1];zcenter=joint(p,groups,'pelvis')[2]
 def J(n):return joint(p,groups,n)
 shoulders={s:J(s+'-shoulder') for s in ('l','r')};elbows={s:J(s+'-elbow') for s in ('l','r')};wrists={s:J(s+'-hand') for s in ('l','r')}
 def pose(q):
  q=np.array(q);original=q.copy();side='l' if q[0]>=0 else 'r';sign=1 if side=='l' else -1
  sh=shoulders[side];el=elbows[side];wr=wrists[side]
  # A-pose to relaxed stance, with a soft shoulder transition.
  w=float(smooth((abs(q[0])-abs(sh[0])*.78)/(.80)))*float(smooth((q[1]-J('pelvis')[1]+1.35)/.75))
  if w>0:
   angle=-sign*math.radians(24)*w;co,si=math.cos(angle),math.sin(angle);rot=np.array([[co,-si,0],[si,co,0],[0,0,1]])
   q=sh+rot@(q-sh)
   e=sh+rot@(el-sh)
   # Preserve fingers and reduce the default forward elbow bend.
   wt=float(smooth((abs(original[0])-abs(el[0])+.2)/1.05))
   phi=math.radians(15)*wt;co,si=math.cos(phi),math.sin(phi)
   q=e+np.array([[1,0,0],[0,co,-si],[0,si,co]])@(q-e)
  return (q-np.array([0,ground,zcenter]))*scale
 def normed(q):return (q-np.array([0,ground,zcenter]))*scale
 file,atlas=make_atlas(gender,hair)
 pieces=[]
 def piece(name,pts,uvs,faces,material,col,filter_fn=None,offset=None,transform=pose):
  n=normals(pts,faces);lookup={};verts=[];tex=[];colors=[];tri=[]
  for f in faces:
   c=pts[[i for i,u in f]].mean(0)
   if filter_fn and not filter_fn(c):continue
   triids=[]
   for i,u in f:
    key=(i,u)
    if key not in lookup:
     q=pts[i];v=q.copy()
     if offset:v+=n[i]*offset(q)
     pos=transform(v);lookup[key]=len(verts);verts.append(pos.tolist())
     if material in ('cloth','leather','metal'):
      # Tile cloth with repeat-like mirrored UVs, keeping all samples in one atlas tile.
      def mirror(x):return 1-abs((x%2)-1)
      tex.append(atlas(material,mirror((q[0]+q[2]*.3)*.55),mirror(q[1]*.60)))
     else:tex.append(atlas(material,*uvs[u]))
     rgb=col(q,n[i]) if callable(col) else col
     colors.append(tuple(float(v) for v in rgb))
    triids.append(lookup[key])
   tri.append(triids)
  if tri:pieces.append({'name':name,'p':verts,'uv':tex,'c':colors,'f':tri})
 neck=J('neck')[1];elbow=abs(elbows['l'][0]);wrist=abs(wrists['l'][0]);cut=elbow-.15 if gender=='male' else wrist-.22
 def exposed(q):return q[1]>neck-(1.0 if gender=='female' else .75) or (abs(q[0])>cut-.40 and q[1]>J('pelvis')[1])
 piece('skin',p,tuv,body,'skin',(1,1,1),exposed)
 for nm,kind in [('low-poly','eye'),('eyebrow001','brow'),(hair,'hair')]:
  pp,uv,ff=proxy(nm,p)
  if gender=='female' and kind=='hair':
   crown,rest=split_crown(pp,ff)
   piece('protected hair crown',pp,uv,crown,kind,(1,1,1));pieces[-1]['preserve_topology']=True
   piece(nm+' strands',pp,uv,rest,kind,(1,1,1))
  else:piece(nm,pp,uv,ff,kind,(1,1,1))
 # Actual helper shell follows body proportions. Original clothing coloration,
 # folds and hem geometry are authored here rather than copied from another game.
 tights=groups['helper-tights'];pel=J('pelvis')[1];knee=J('l-knee')[1]
 def clothe(q):return q[1]<neck-.18 and (abs(q[0])<cut+.20 or q[1]<pel) and (gender=='male' or q[1]>pel-.3 or q[1]<knee-.58)
 def boot(q):return q[1]<knee-.58
 def upper(q):return q[1]>pel-.18 or abs(q[0])>2.6 and q[1]>pel
 def fabric(q,n):
  v= .91+.055*math.sin(q[1]*3.9+q[0]*3.0)+.035*math.sin(q[2]*7.2-q[1]*6.8)
  base=(.52,.43,.29) if gender=='male' else (.29,.37,.27)
  if not upper(q):base=(.24,.24,.19)
  return np.array(base)*v
 def wrinkle(q):
  return .065+.045*math.sin(q[1]*3.7+q[0]*4.5)*math.sin(q[2]*4.5+q[0]*2)+(.055 if not upper(q) else .025)
 # Offset the helper shell, then clip to clean neck and sleeve boundaries.
 waist=pel+.7;hem=pel-2.0;raw_normals=normals(p,tights);shell=np.asarray([q+raw_normals[i]*wrinkle(q) for i,q in enumerate(p)])
 def plain_piece(name,v,f,material,col,transform=pose):
  piece(name,np.asarray(v),np.zeros((1,2)),[tuple((i,0) for i in t) for t in f],material,col,transform=transform)
 upper_faces=[[i for i,u in f] for f in tights]
 torso,tf=clip_shell(shell,upper_faces,[(1,1,neck+(.03 if gender=='male' else -.10)),(0,1,cut+.20),(0,-1,cut+.20),(1,-1,-waist)])
 if gender=='male':
  boundary,center,lower=extend_tunic(torso,tf,waist,hem)
  def tunic_pose(q):
   # Arm relaxation must never pull the hem sideways at hip height.
   w=float(smooth((q[1]-waist)/.8));return normed(q)*(1-w)+pose(q)*w
  plain_piece('continuous wool tunic',torso,tf,'cloth',lambda q,n: np.array((.52,.43,.29))*(.92+.05*math.sin(q[1]*3.9+q[0]*3)),tunic_pose)
  bv,bf=belt_mesh(torso,boundary,center,waist);plain_piece('fitted belt',bv,bf,'leather',(.23,.14,.075),tunic_pose)
  # Leave trousers under the hem; no competing shell through the tunic.
  pants,pf=clip_shell(shell,upper_faces,[(1,1,hem+.18),(1,-1,-(knee-.64))]);plain_piece('work trousers',pants,pf,'cloth',(.24,.24,.19))
 else:
  dress_hem=ground+.68
  boundary,center,skirt_rings,angles=extend_dress(torso,tf,waist,dress_hem)
  def dress_pose(q):
   # Sleeve vertices follow the same full pose as the anatomical arms.
   # Only the central torso blends into the unposed skirt.
   if q[1]>waist and abs(q[0])>2.0:return pose(q)
   w=float(smooth((q[1]-waist)/.8));return normed(q)*(1-w)+pose(q)*w
  def dress_color(q,n):
   base=np.array((.30,.38,.28));shade=.93+.055*math.sin(q[1]*3.3+q[0]*4.1)+.022*math.cos(q[2]*7)
   # Integrated dyed neckline and cuffs, rather than loose floating rings.
   if q[1]>neck-.27 or (abs(q[0])>cut-.05 and q[1]>waist+.65):base*=.83
   if q[1]<dress_hem+.23:base*=.88
   return base*shade
  plain_piece('continuous wool dress',torso,tf,'cloth',dress_color,dress_pose)
  av,af=fitted_apron(torso,skirt_rings,angles,center)
  def apron_color(q,n):
   shade=.95+.045*math.sin(q[1]*2.2+q[0]*5)+.025*math.cos(q[2]*4)
   if q[1]<dress_hem+1.45:shade*=.90
   return np.array((.70,.60,.44))*shade
  plain_piece('fitted linen apron',av,af,'cloth',apron_color,dress_pose)
  bv,bf=belt_mesh(torso,boundary,center,waist);plain_piece('fitted leather belt',bv,bf,'leather',(.22,.13,.075),dress_pose)
 boot_shell=np.asarray([q+raw_normals[i]*(.105+.025*math.sin(q[1]*7)) for i,q in enumerate(p)])
 boot_v,boot_f=clip_shell(boot_shell,upper_faces,[(1,1,knee-.50)]);plain_piece('boots',boot_v,boot_f,'leather',(.26,.17,.10))
 # Solid buckle shape with bevel-like inset shading via small closed boxes.
 def box(name,x,y,z,sx,sy,sz,col):
  pp=np.array([(x+i*sx,y+j*sy,z+k*sz) for i in (-1,1) for j in (-1,1) for k in (-1,1)])
  faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];ff=[]
  for a,b,c,d in faces:ff.extend([((a,0),(b,0),(c,0)),((a,0),(c,0),(d,0))])
  piece(name,pp,np.array([[.5,.5]]),ff,'metal',col,transform=normed)
 buckle_z=max(v[2] for v in bv)+.04
 box('buckle',0,waist-.025,buckle_z,.16,.10,.045,(.47,.34,.18))
 anchors={k:pose(J(n)).tolist() for k,n in {'head':'head','neck':'neck','pelvis':'pelvis','spine':'spine-2','eyes':'l-eye'}.items()}
 anchors['eyes']=(.5*(np.array(anchors['eyes'])+np.asarray(pose(J('r-eye'))))).tolist()
 for side,key in [('l','L'),('r','R')]:
  for tag,n in [('shoulder','shoulder'),('elbow','elbow'),('wrist','hand'),('palm','hand-2'),('hip','upper-leg'),('knee','knee'),('ankle','ankle'),('foot','foot-1')]:anchors[tag+'.'+key]=pose(J(side+'-'+n)).tolist()
 if include_finger_anchors:
  for side,key in (('l','L'),('r','R')):
   for f in range(1,6):
    for i in range(1,5):anchors[f'finger.{key}.{f}.{i}']=pose(J(f'{side}-finger-{f}-{i}')).tolist()
 return pieces,file,anchors
def main():
 cfg=json.loads((OUT/'recipes.json').read_text());requested=set(sys.argv[1:]);assert requested<=set(cfg),'Unknown character ID'
 manifest=json.loads((OUT/'manifest.json').read_text()) if requested else {'version':1,'unit':'metres','assets':{}}
 for key,spec in cfg.items():
  if requested and key not in requested:continue
  pieces,atlas,anchors=build(spec['gender'],spec['hair'],spec['stature'])
  print(key,[(p['name'],len(p['f'])) for p in pieces],flush=True)
  lods=[]
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);raw=d/'input.json';raw.write_text(json.dumps(pieces))
   for lod,target in enumerate((12200,5500)):
    dst=d/'mesh.json';subprocess.run(['blender','-b','-t','4','--python-exit-code','1','-P',str(Path(__file__).with_name('decimate_character_pilot.py')),'--',str(raw),str(dst),str(target)],check=True,stdout=subprocess.DEVNULL)
    m=Mesh();records=json.loads(dst.read_text())
    for r in records:
     offset=len(m.p)
     for p,n,uv,c in zip(r['p'],r['n'],r['uv'],r['c']):m.vert(np.array(p),np.array(n),uv,c)
     for f in r['f']:m.tri(*(offset+i for i in f))
    p=np.array(m.p);dy=p[:,1].min();p[:,1]-=dy;m.p=p.tolist()
    if lod==0:
     bounds={'min':p.min(0).round(6).tolist(),'max':p.max(0).round(6).tolist()}
     anchors={k:[round(q[0],6),round(q[1]-dy,6),round(q[2],6)] for k,q in anchors.items()}
    model=write_glb(OUT/'models'/f'{key}-lod{lod}.glb',[m],[{'name':'Pilot atlas','alphaMode':'MASK','alphaCutoff':.5,'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.94}}],[(key+'-atlas',atlas,'image/png')],[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV Alpha 11E pilot',key,ROOT)
    model['lod']=lod
    if any(r.get('protected_triangles') for r in records):model['protected_hair_triangles']=sum(r.get('protected_triangles',0) for r in records)
    lods.append(model);print(key,lod,model['triangles'],model['bytes'],flush=True)
  assert lods[0]['triangles']<=13000 and lods[1]['triangles']<lods[0]['triangles']*.72
  manifest['assets'][key]={**spec,'kind':'character-pilot','bounds':bounds,'height':bounds['max'][1],'width':bounds['max'][0]-bounds['min'][0],'depth':bounds['max'][2]-bounds['min'][2],'anchors':anchors,'model':lods[0],'lods':lods}
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
