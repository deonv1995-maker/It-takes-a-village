"""Forest-floor asset pack, authored in metres/Y-up. Rebuild: python tools/build_vegetation.py."""
from pathlib import Path
from PIL import Image
import numpy as np
import json,math,random
from asset_geometry import Mesh,vec,unit,tube,card,weighted
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'art/vegetation'; TREE=ROOT/'art/trees'
for d in ['models','textures']: (OUT/d).mkdir(parents=True,exist_ok=True)
SAMPLERS={'repeat':{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729},'clamp':{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}}
SPEC={
'fern':dict(label='Woodland fern',habitat='shade',height=.73,scale=[.65,1.35],weight=1.15,range=27,cell=0),
'grass':dict(label='Forest grass tuft',habitat='edge',height=.48,scale=[.46,1.22],weight=2.5,range=22,cell=1),
'wildflower':dict(label='Woodland wildflowers',habitat='light',height=.48,scale=[.65,1.18],weight=.4,range=21,cell=2),
'berry-bush':dict(label='Berry bush',habitat='shade',height=1.02,scale=[.72,1.35],weight=.48,range=38,cell=3),
'moss':dict(label='Moss and leaf litter',habitat='damp',height=.03,scale=[.65,1.45],weight=.85,range=21,cell=5),
'mushrooms':dict(label='Mushroom cluster',habitat='damp',height=.25,scale=[.65,1.15],weight=.13,range=16),
'sapling':dict(label='Young birch',habitat='edge',height=2.25,scale=[.7,1.22],weight=.15,range=44),
'fallen-log':dict(label='Fallen log',habitat='shade',height=.45,scale=[.75,1.2],weight=.09,range=35),
'branch-litter':dict(label='Fallen twigs and branches',habitat='shade',height=.09,scale=[.7,1.25],weight=.3,range=19),
}
def cutouts():
 atlas=Image.open(OUT/'source/forest-floor-atlas.png').convert('RGBA');w,h=atlas.size
 for name,cfg in SPEC.items():
  if 'cell' not in cfg:continue
  c=cfg['cell'];x=c%3;y=c//3
  tile=atlas.crop((round(w*x/3),round(h*y/2),round(w*(x+1)/3),round(h*(y+1)/2)))
  a=np.array(tile);mask=a[:,:,3]>=210
  yy,xx=np.where(mask)
  if len(xx):
   box=(max(0,int(xx.min())-8),max(0,int(yy.min())-8),min(tile.width,int(xx.max())+9),min(tile.height,int(yy.max())+9));tile=tile.crop(box)
  tile.thumbnail((384,384),Image.Resampling.LANCZOS)
  # Technical trim preserves the original alpha edges; leaves below the shader cutoff are not made opaque.
  tile.save(OUT/'textures'/f'{name}.png',optimize=True)
 # Original mushroom artwork supplies close-range material samples for volumetric geometry.
 # These technical sample crops omit the transparent cutout perimeter.
 for label,rect in [('mushroom-cap',(600,640,770,680)),('mushroom-stem',(680,760,708,820))]:
  sx=w/1536;sy=h/1024
  sample=atlas.crop(tuple(round(v*(sx if i%2==0 else sy)) for i,v in enumerate(rect))).convert('RGB').resize((128,128),Image.Resampling.LANCZOS)
  sample.save(OUT/'textures'/f'{label}.jpg',quality=88,optimize=True)
 # Procedural end-grain material, deliberately low-frequency rings with off-center growth.
 n=192;y,x=np.mgrid[0:n,0:n];xx=(x-n*.52)/(n*.48);yy=(y-n*.49)/(n*.48)
 r=np.sqrt(xx*xx+yy*yy);ang=np.arctan2(yy,xx)
 rings=.5+.5*np.sin(r*53+np.sin(ang*5)*.5+np.sin(r*19)*.7)
 shade=.82+.16*rings+.08*np.sin(ang*17+r*20)
 color=np.clip(np.array([185,146,92])[None,None,:]*shade[:,:,None],0,255).astype(np.uint8)
 Image.fromarray(color).save(OUT/'textures'/'wood-endgrain.jpg',quality=90,optimize=True)
def curved_card(mesh,center,w,h,angle,bend,tint):
 u=vec(math.cos(angle),0,math.sin(angle));v=vec(-math.sin(angle),0,math.cos(angle));start=len(mesh.p)
 for i,(f,span) in enumerate([(0,.72),(.55,1.0),(1,.84)]):
  p=center+vec(0,h*f,0)+v*(bend*f*f)
  normal=unit(v-vec(0,2*bend*f/max(.01,h),0))
  for side in [-1,1]:mesh.vert(p+u*(side*w*.5*span),normal,[0 if side<0 else 1,1-f],tint)
 for i in range(2):
  a=start+i*2;mesh.tri(a,a+1,a+2);mesh.tri(a+1,a+3,a+2)
def foliage(name,n,h,w,bend):
 m=Mesh();rr=random.Random(712+len(name))
 for j in range(n):
  a=j*math.pi/n+rr.uniform(-.2,.2)
  c=vec(rr.uniform(-.09,.09)*w,0,rr.uniform(-.09,.09)*w)
  tint=rr.uniform(.84,1.0);curved_card(m,c,w*rr.uniform(.88,1.12),h*rr.uniform(.88,1.10),a,bend*rr.uniform(.8,1.15),[tint,tint,min(1,tint*.94)])
 return m
def moss():
 m=Mesh();n=vec(0,1,0);r=.56
 for p,uv in [(vec(-r,.028,-r),[0,0]),(vec(r,.028,-r),[1,0]),(vec(r,.028,r),[1,1]),(vec(-r,.028,r),[0,1])]:m.vert(p,n,uv,[.80,.9,.78])
 m.tri(0,2,1);m.tri(0,3,2);return m
def lathe(mesh,origin,rings,sides,colors,phase=0):
 start=len(mesh.p)
 for k,(y,rad) in enumerate(rings):
  p0=rings[max(k-1,0)];p1=rings[min(k+1,len(rings)-1)]
  dy=p1[0]-p0[0];dr=p1[1]-p0[1]
  for j in range(sides+1):
   a=phase+2*math.pi*j/sides;d=vec(math.cos(a),0,math.sin(a));v=origin+d*rad+vec(0,y,0)
   normal=unit(d*dy-vec(0,dr,0));col=np.array(colors[k])*(.94+.06*math.sin(a*5+k*.5))
   mesh.vert(v,normal,[j/sides,k/max(1,len(rings)-1)],col.tolist())
 for k in range(len(rings)-1):
  for j in range(sides):
   a=start+k*(sides+1)+j;b=a+1;c=a+sides+1;d=c+1
   mesh.tri(a,c,b);mesh.tri(b,c,d)
def mushrooms():
 stems=Mesh();caps=Mesh();rr=random.Random(14)
 for x,z,s in [(0,0,1.0),(.13,.09,.63),(-.12,.08,.72)]:
  o=vec(x,0,z);st=.17*s;r=.105*s
  lathe(stems,o,[(0,.028*s),(st*.35,.026*s),(st,.020*s)],7,[(.72,.72,.69),(.94,.94,.91),(1,1,.97)],rr.random())
  # Full 3D cap, rounded dome, pigmented top and lighter underside.
  lathe(caps,o,[(st,.014*s),(st-.011*s,r*.70),(st+.003*s,r),(st+.05*s,r*.88),(st+.083*s,r*.48),(st+.095*s,.001*s)],12,[(.66,.64,.55),(.74,.72,.62),(.91,.83,.70),(.96,.94,.90),(1,1,.99),(.96,.96,.94)],rr.random())
 return stems,caps
def sapling():
 wood=Mesh();leaf=Mesh();rr=random.Random(34)
 pts=[vec(0,0,0),vec(.025,.55,-.03),vec(.09,1.15,.04),vec(.03,1.68,.08),vec(-.10,2.20,.16)]
 tube(wood,pts,[.052,.043,.028,.018,.004],6,rr,'birch')
 for j in range(6):
  f=.28+j*.105;a=j*2.4;d=vec(math.cos(a),0,math.sin(a));b=weighted(pts[min(3,int(f*4))],pts[min(4,int(f*4)+1)],f*4-int(f*4))
  end=b+d*(.48*(1-.55*j/6))+vec(0,.30,0)
  tube(wood,[b,weighted(b,end,.55),end],[.022,.012,.004],5,rr,'birch')
  for k in range(3):card(leaf,end+vec(0,.05*k,0),.62*(1-j*.04),unit(vec(rr.uniform(-1,1),rr.uniform(.1,.8),rr.uniform(-1,1))),rr,[.90,1,.84],'birch')
 for j in range(3):card(leaf,pts[-1]+vec(0,-.1*j,0),.53,unit(vec(math.cos(j*2.1),.4,math.sin(j*2.1))),rr,[.92,1,.87],'birch')
 return wood,leaf
def log():
 bark=Mesh();ends=Mesh();rr=random.Random(90);pts=[vec(-1.25,.23,-.04),vec(-.68,.25,.015),vec(0,.22,0),vec(.7,.19,.05),vec(1.24,.18,.12)];radii=[.24,.25,.23,.20,.18];sides=12;rough=[rr.uniform(.88,1.1) for _ in range(sides)]
 for k,p in enumerate(pts):
  for j in range(sides+1):
   a=2*math.pi*j/sides;d=vec(0,math.cos(a),math.sin(a))
   bark.vert(p+d*radii[k]*rough[j%sides],d,[j/sides, (p[0]+1.25)*.65],[.85,.90,.78] if j in (1,2,3) else [1,1,1])
 for k in range(len(pts)-1):
  for j in range(sides):
   a=k*(sides+1)+j;b=a+1;c=a+sides+1;d=c+1;bark.tri(a,b,c);bark.tri(b,d,c)
 for k,sign in [(0,-1),(len(pts)-1,1)]:
  base=len(ends.p);normal=vec(sign,0,0);ends.vert(pts[k],normal,[.5,.5],[1,1,1])
  for j in range(sides):
   a=2*math.pi*j/sides;rad=radii[k]*rough[j];ends.vert(pts[k]+vec(0,math.cos(a)*rad,math.sin(a)*rad),normal,[.5+.48*math.cos(a),.5+.48*math.sin(a)],[.9,.9,.9])
  for j in range(sides):
   a=base+1+j;b=base+1+(j+1)%sides
   ends.tri(base,a,b) if sign>0 else ends.tri(base,b,a)
 return bark,ends
def branches():
 m=Mesh();rr=random.Random(5)
 for k in range(3):
  a=rr.uniform(-.7,.7);d=vec(math.cos(a),0,math.sin(a));c=vec(rr.uniform(-.25,.25),.055+rr.uniform(0,.045),rr.uniform(-.22,.22));l=rr.uniform(.3,.66)
  tube(m,[c-d*l,c-d*l*.2+vec(0,.03,0),c+d*l],[.041,.032,.008],6,rr,'oak')
  tube(m,[c,c+d*l*.3+vec(-d[2],.08,d[0])*.16],[.022,.005],5,rr,'oak')
 return m
def material(name,i,cut=None):
 m={'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.94}}
 if cut is not None:m.update(doubleSided=True,alphaMode='MASK',alphaCutoff=cut)
 return m
def pack(name,meshes,images):
 mats=[];spec=[];sam=[];defs=[]
 for i,(label,path,mime,clamp,cut) in enumerate(images):
  mats.append(material(label,i,cut));spec.append((label,path,mime));sam.append(SAMPLERS['clamp' if clamp else 'repeat']);defs.append({'source':i,'sampler':i})
 return write_glb(OUT/'models'/f'{name}.glb',meshes,mats,spec,sam,defs,'It Takes a Village woodland vegetation kit v1',name,ROOT)
def main():
 cutouts();manifest={'version':1,'units':'metres','upAxis':'Y','assets':{}}
 bark=lambda name:(f'{name}-bark',TREE/'textures'/f'{name}-bark.jpg','image/jpeg',False,None)
 leaves=lambda name:(f'{name}-foliage',TREE/'textures'/f'{name}-foliage.png','image/png',True,.83)
 for name,cfg in SPEC.items():
  if name in ('fern','grass','wildflower','berry-bush'):
   mesh=foliage(name,{'fern':4,'grass':3,'wildflower':2,'berry-bush':5}[name],cfg['height'],{'fern':.91,'grass':.56,'wildflower':.42,'berry-bush':1.12}[name],{'fern':.20,'grass':.12,'wildflower':.04,'berry-bush':.10}[name])
   images=[(f'floor-{name}',OUT/'textures'/f'{name}.png','image/png',True,.61 if name=='wildflower' else .81)];meshes=[mesh]
  elif name=='moss':meshes=[moss()];images=[('floor-moss',OUT/'textures'/'moss.png','image/png',True,.81)]
  elif name=='mushrooms':meshes=list(mushrooms());images=[(f'mushroom-{part}',OUT/'textures'/f'mushroom-{part}.jpg','image/jpeg',True,None) for part in ('stem','cap')]
  elif name=='sapling':meshes=list(sapling());images=[bark('birch'),leaves('birch')]
  elif name=='fallen-log':meshes=list(log());images=[bark('oak'),('wood-endgrain',OUT/'textures'/'wood-endgrain.jpg','image/jpeg',True,None)]
  else:meshes=[branches()];images=[bark('oak')]
  manifest['assets'][name]=dict({k:v for k,v in cfg.items() if k!='cell'},model=pack(name,meshes,images))
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
