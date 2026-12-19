"""Build original reusable terrain materials and stone GLBs (Y-up, metres)."""
import json,math,random
from pathlib import Path
import numpy as np
from PIL import Image
from asset_geometry import Mesh,unit,vec
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'art/terrain'
for d in ('models','textures','previews'): (OUT/d).mkdir(parents=True,exist_ok=True)
LAYERS=['humus','moss','trail','stone']
# Dimension is full bounding footprint X, height, Z; radius is conservative collision hint.
SPEC={
 'loose-stone':dict(label='Loose woodland stone',size=[.31,.18,.24],sides=8,rings=3,seed=82,scale=[.65,1.5],weight=2.6,range=25,radius=0,material='stone'),
 'slate':dict(label='Layered slate',size=[.85,.28,.49],sides=8,rings=3,seed=123,scale=[.7,1.4],weight=1.4,range=34,radius=0,material='stone'),
 'boulder':dict(label='Weathered boulder',size=[1.48,1.04,1.16],sides=11,rings=4,seed=39,scale=[.75,1.4],weight=.65,range=53,radius=.65,material='stone'),
 'moss-boulder':dict(label='Moss-covered boulder',size=[1.35,.78,1.12],sides=11,rings=4,seed=142,scale=[.72,1.48],weight=.85,range=53,radius=.59,material='moss-stone'),
 'outcrop':dict(label='Fractured rock outcrop',size=[2.55,1.48,1.54],sides=10,rings=4,seed=720,scale=[.75,1.35],weight=.26,range=68,radius=1.12,material='stone'),
 'pebbles':dict(label='Small pebble cluster',size=[.32,.12,.28],sides=7,rings=3,seed=424,scale=[.65,1.4],weight=2.2,range=18,radius=0,material='stone')
}
def seamless(tile):
 # Overlap the texture's overscan across each periodic edge. Blend actual
 # neighboring texels rather than stretching a single edge pixel into a band.
 n=256;k=18
 a=np.asarray(tile.resize((n+2*k,n+2*k),Image.Resampling.LANCZOS),dtype=np.float32)
 for axis in (0,1):
  b=np.swapaxes(a,0,axis);out=b[k:k+n].copy()
  f=(.25+.25*np.cos(np.linspace(0,math.pi,k)))[:,None,None]
  out[:k]=out[:k]*(1-f)+b[k+n:k+n+k]*f
  out[-k:]=out[-k:]*(1-f[::-1])+b[:k]*f[::-1]
  a=np.swapaxes(out,0,axis)
 return np.clip(a,0,255).astype('uint8')
def make_textures():
 atlas=Image.open(OUT/'source/ground-material-sheet.png').convert('RGB');w,h=atlas.size
 tiles={}
 for i,name in enumerate(LAYERS):
  x=i%2;y=i//2; tile=atlas.crop((round(w*x/2)+6,round(h*y/2)+6,round(w*(x+1)/2)-6,round(h*(y+1)/2)-6))
  a=seamless(tile);tiles[name]=a;Image.fromarray(a).save(OUT/'textures'/f'{name}.jpg',quality=91,optimize=True,subsampling=0)
 # Seamlessly repeating moss/stone composite for one opaque stone material.
 y,x=np.mgrid[0:256,0:256]*math.tau/256
 mask=np.clip((np.sin(3*x+np.cos(2*y))+np.cos(2*y+np.sin(3*x))+.4*np.sin(9*x+7*y)+.35)*.42,0,1)
 mask=mask*mask*(3-2*mask)
 composite=tiles['stone']*(1-mask[:,:,None])+tiles['moss']*mask[:,:,None]
 Image.fromarray(np.clip(composite,0,255).astype('uint8')).save(OUT/'textures/moss-stone.jpg',quality=91,optimize=True,subsampling=0)
def rock(mesh,center,size,sides,rings,rng):
 sx,sy,sz=size; phase=rng.uniform(0,math.tau)
 pts=[];rough=[rng.uniform(.82,1.14) for _ in range(sides)]
 # Below-ground heel, broad shoulder, irregular rising crown. Nonuniform offsets break symmetry.
 levels=[(-.16,.66),(.14,1),(.63,.82),(.92,.37)] if rings==4 else [(-.22,.70),(.29,1),(.80,.62)]
 for k,(y,r) in enumerate(levels):
  offset=vec(rng.uniform(-.11,.11)*sx,0,rng.uniform(-.11,.11)*sz)
  for j in range(sides):
   a=phase+math.tau*j/sides+(k*.11 if rings==4 else k*.17)
   p=center+offset+vec(math.cos(a)*sx*.5*r*rough[j],(y+rng.uniform(-.09,.09))*sy,math.sin(a)*sz*.5*r*rough[j])
   pts.append(p)
 pts.append(center+vec(rng.uniform(-.14,.14)*sx,sy,rng.uniform(-.14,.14)*sz))
 pts.append(center+vec(0,-.22*sy,0));top=len(pts)-2;bottom=len(pts)-1
 faces=[]
 for k in range(rings-1):
  for j in range(sides):
   a=k*sides+j;b=k*sides+(j+1)%sides;c=a+sides;d=b+sides
   faces.extend([(a,c,b),(b,c,d)] if rng.random()<.5 else [(a,c,d),(a,d,b)])
 for j in range(sides):
  faces.extend([((rings-1)*sides+j,top,(rings-1)*sides+(j+1)%sides),(j,(j+1)%sides,bottom)])
 for face in faces:
  a,b,c=[pts[i] for i in face];n=unit(np.cross(b-a,c-a))
  if np.dot(n,(a+b+c)/3-center)<0:b,c=c,b;n=-n
  axis=int(np.argmax(np.abs(n)));coord=[i for i in range(3) if i!=axis]
  tint=rng.uniform(.86,1.02);start=len(mesh.p)
  for p in (a,b,c):
   smooth=unit((p-center)/np.array([sx,sy,sz]));nn=unit(n*.81+smooth*.19)
   shade=tint*(.77+.23*np.clip((p[1]-center[1])/max(.01,sy),0,1))
   mesh.vert(p,nn,[float(p[coord[0]]/1.1+.35),float(p[coord[1]]/1.1+.41)],[shade,shade,shade])
  mesh.tri(start,start+1,start+2)
def main():
 make_textures();assets={}
 for key,s in SPEC.items():
  rng=random.Random(s['seed']);m=Mesh()
  if key=='pebbles':
   for x,z,f in [(-.10,.025,.72),(.14,-.04,.8),(.045,.17,.55),(-.13,-.14,.48)]:
    rock(m,vec(x,0,z),[v*f for v in s['size']],s['sides'],s['rings'],rng)
  elif key=='outcrop':
   rock(m,vec(-.34,0,0),s['size'],s['sides'],s['rings'],rng);rock(m,vec(.86,0,.16),[1.15,.77,.95],8,3,rng)
  else:rock(m,vec(0,0,0),s['size'],s['sides'],s['rings'],rng)
  mat=s['material'];name='terrain-'+mat
  materials=[{'name':name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.,'roughnessFactor':.94}}]
  model=write_glb(OUT/'models'/f'{key}.glb',[m],materials,[(name,OUT/'textures'/f'{mat}.jpg','image/jpeg')],[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV stone pack 01',key,ROOT)
  assets[key]={**s,'model':model};print(key,model['triangles'],model['bytes'])
 data={'version':1,'unit':'metres','layers':[{'key':k,'path':str((OUT/'textures'/f'{k}.jpg').relative_to(ROOT)),'tileMeters':2.0} for k in LAYERS],'assets':assets}
 (OUT/'manifest.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
