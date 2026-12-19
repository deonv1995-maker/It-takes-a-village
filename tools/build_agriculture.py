"""Portable field-cell visual assets. Crop data and parcel placement are separate
from geometry and future farming gameplay. Each tile is precisely 2 × 2 metres."""
import math,random,json
import numpy as np
from pathlib import Path
from PIL import Image
from asset_geometry import Mesh,vec,unit
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/agriculture'
SPEC=json.loads((OUT/'parcels.json').read_text());SIZE=SPEC['cellMeters'];HALF=SIZE/2
for d in ['models','textures','previews']:(OUT/d).mkdir(exist_ok=True)
# Plain colour texture for the opaque vertex-coloured foliage; shared terrain albedo
# provides original soil texture without adding a second high-resolution atlas.
Image.new('RGB',(8,8),(255,255,255)).save(OUT/'textures'/'crop-white.jpg',quality=95)
def face(m,pts,color,uv=None,normal=None):
 p=[vec(*q) for q in pts];n=unit(np.cross(p[1]-p[0],p[2]-p[0]))
 if normal is not None and np.dot(n,normal)<0:p.reverse();n=-n;uv=uv[::-1] if uv else None
 ids=[m.vert(q,n,uv[i] if uv else [q[0]/2,q[2]/2],list(color)) for i,q in enumerate(p)]
 for i in range(1,len(ids)-1):m.tri(ids[0],ids[i],ids[i+1])

def soil(state):
 m=Mesh();rr=random.Random(625);n=24
 def elevation(x,z):
  # All tile edges are exact matches at a low profile. Ridges taper at seams.
  fade=min(1,(HALF-abs(x))*12,(HALF-abs(z))*12)
  if state=='untilled':return .018+fade*(.035+.028*math.sin(x*9+math.cos(z*6))*math.sin(z*7))
  phase=(x+HALF)/SIZE*4*math.tau
  return .018+fade*(.018+.070*(.5+.5*math.cos(phase))**2)
 for i in range(n):
  for j in range(6):
   x0=-HALF+i*SIZE/n;x1=-HALF+(i+1)*SIZE/n;z0=-HALF+j*SIZE/6;z1=-HALF+(j+1)*SIZE/6
   q=[(x0,elevation(x0,z0),z0),(x0,elevation(x0,z1),z1),(x1,elevation(x1,z1),z1),(x1,elevation(x1,z0),z0)]
   # Furrow valley retains a visibly darker brown.
   mid=(x0+x1)/2;level=.62+.20*(.5+.5*math.cos((mid+HALF)/SIZE*4*math.tau)) if state!='untilled' else .89
   t=level*rr.uniform(.94,1.04);face(m,q,(t,t*.90,t*.73) if state!='untilled' else (t,t*.99,t*.87))
 return m

def leaf(m,c,a,l,w,y,color):
 x,z=c;d=vec(math.cos(a),0,math.sin(a));u=vec(-d[2],0,d[0]);base=vec(x,y,z)
 mid=base+d*l*.56+vec(0,l*.34,0);tip=base+d*l+vec(0,l*.25,0)
 ridge=mid+vec(0,w*.14,0);left=mid-u*w*.5;right=mid+u*w*.5
 # Real folded surface, no overlapping or coplanar decorative faces.
 for q,tint in [([base,left,ridge],color),([left,tip,ridge],color),([base,ridge,right],tuple(min(1,c*1.08) for c in color)),([ridge,tip,right],tuple(min(1,c*1.08) for c in color))]:
  face(m,q,tint,normal=(0,1,0))

def stalk(m,x,z,h,rr,ripe=False,stubble=False):
 a=rr.uniform(0,math.tau);d=vec(math.cos(a),0,math.sin(a));u=vec(-d[2],0,d[0]);base=vec(x,.055,z);tip=base+d*rr.uniform(.025,.11)*h+vec(0,h,0);width=.006 if ripe else .010
 color=(.52,.33,.10) if stubble else (.78,.58,.24) if ripe else (.32,.51,.16)
 for axis in [d,u]:face(m,[base-axis*width,base+axis*width,tip+axis*width*.40,tip-axis*width*.40],color)
 if stubble:return
 for f in [.28,.57]:
  a2=a+rr.uniform(-1.5,1.5);b=base+(tip-base)*f;leaf(m,(b[0],b[2]),a2,h*.25,.023,b[1],(.63,.49,.20) if ripe else (.23,.49,.12))
 if ripe:
  # Tapered faceted wheat ear plus delicate pointed awns.
  b=tip-vec(0,.14,0);c=tip+vec(0,.055,0);rad=rr.uniform(.021,.031)
  for j in range(4):
   q=a+j*math.pi/2;qn=q+math.pi/2;v=vec(math.cos(q)*rad,0,math.sin(q)*rad);v2=vec(math.cos(qn)*rad,0,math.sin(qn)*rad)
   p0=b+v*.62;p1=b+v2*.62;p2=tip+v2;p3=tip+v
   face(m,[p0,p1,p2,p3],(.98,.76+.05*(j%2),.33))
   face(m,[p3,p2,c],(.99,.83,.41))
   face(m,[p3,c,c+v*.7+vec(0,.055,0)],(.91,.70,.29))

def wheat(stage):
 m=Mesh();rr=random.Random(811)
 for i in range(4):
  for j in range(7):
   x=-.75+i*.5+rr.uniform(-.045,.045);z=-.85+j*.28+rr.uniform(-.035,.035)
   if stage=='seeded':
    for _ in range(3):
     xx=x+rr.uniform(-.04,.04);zz=z+rr.uniform(-.04,.04)
     face(m,[(xx-.017,.092,zz),(xx,.101,zz-.009),(xx+.017,.092,zz),(xx,.101,zz+.009)],(.71,.51,.25),normal=(0,1,0))
    continue
   for k in range(3):
    h=rr.uniform(.25,.42) if stage=='growing' else rr.uniform(.70,.99) if stage=='ripe' else rr.uniform(.075,.15)
    stalk(m,x+rr.uniform(-.085,.085),z+rr.uniform(-.07,.07),h,rr,stage=='ripe',stage=='harvested')
 return m

def cabbage():
 m=Mesh();rr=random.Random(294)
 for i in range(3):
  for j in range(3):
   x=-.64+i*.64+rr.uniform(-.03,.03);z=-.63+j*.63+rr.uniform(-.04,.04)
   for k in range(8):leaf(m,(x,z),k*math.tau/8+rr.uniform(-.19,.19),rr.uniform(.22,.28),.19,.072,(.20,.43,.16))
   # Layered, rounded closed cabbage head with radial subtle green variation.
   n=10;phase=rr.random();rings=[(.09,.07),(.14,.153),(.23,.172),(.30,.133),(.34,.064),(.35,.004)]
   def v(ring,k):
    y,r=rings[ring];a=phase+k*math.tau/n
    return vec(x+math.cos(a)*r*(1+.045*math.sin(a*3)),y,z+math.sin(a)*r)
   for ring in range(len(rings)-1):
    for k in range(n):
     a=v(ring,k);b=v(ring,k+1);c=v(ring+1,k+1);d=v(ring+1,k)
     shade=.94+.08*math.sin(k*2.4+ring);col=(.36+.065*ring,.53+.054*ring,.23+.052*ring)
     face(m,[a,d,c,b],tuple(min(1,q*shade) for q in col),normal=(a+b+c+d)/4-vec(x,.205,z))
   for k in range(7):
    a=phase+k*math.tau/7;d=vec(math.cos(a),0,math.sin(a));u=vec(-d[2],0,d[0]);center=vec(x,.14,z)
    points=[center+d*.08,center+d*.21-u*.08+vec(0,.04,0),center+d*.20+vec(0,.135,0),center+d*.21+u*.08+vec(0,.04,0)]
    face(m,points,(.35,.58,.25),normal=d)
 return m

def carrot():
 m=Mesh();rr=random.Random(17)
 for i in range(4):
  for j in range(6):
   x=-.75+i*.5+rr.uniform(-.04,.04);z=-.83+j*.33+rr.uniform(-.035,.035)
   for k in range(6):
    a=k*math.tau/6+rr.uniform(-.3,.3);leaf(m,(x,z),a,.12,.038,.095,(.24,.49,.12))
    b=vec(x,.085,z);end=b+vec(math.cos(a)*.085,.26+rr.random()*.09,math.sin(a)*.085);u=vec(-math.sin(a)*.016,0,math.cos(a)*.016)
    face(m,[b-u,b+u,end+u*.2,end-u*.2],(.25,.52,.12))
    for f in [.45,.72]:
     p=b+(end-b)*f
     leaf(m,(p[0],p[2]),a+1.2,.075,.045,p[1],(.33,.55,.16));leaf(m,(p[0],p[2]),a-1.2,.075,.045,p[1],(.30,.52,.14))
   face(m,[(x-.032,.095,z),(x,.102,z-.028),(x+.032,.095,z),(x,.102,z+.028)],(.75,.34,.10),normal=(0,1,0))
 return m

def build():
 variants={
 'field-untilled':('Untilled soil','untilled',None),
 'field-tilled':('Tilled furrows','tilled',None),
 'field-seeded':('Seeded furrows','seeded',wheat('seeded')),
 'wheat-growing':('Young green wheat','growing',wheat('growing')),
 'wheat-ripe':('Ripe golden wheat','ripe',wheat('ripe')),
 'wheat-harvested':('Harvested wheat stubble','harvested',wheat('harvested')),
 'cabbage-ripe':('Mature cabbage rows','ripe',cabbage()),
 'carrot-ripe':('Mature carrot rows','ripe',carrot())}
 manifest={'version':1,'cellMeters':SIZE,'assets':{},'crops':SPEC['crops'],'states':SPEC['stages'],'parcels':SPEC['parcels']}
 for key,(label,state,crop) in variants.items():
  meshes=[soil(state)]+([crop] if crop is not None else []);images=[('field-soil',ROOT/'art/terrain/textures/humus.jpg','image/jpeg')]+([('crop-white',OUT/'textures/crop-white.jpg','image/jpeg')] if crop is not None else [])
  mats=[{'name':n,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.96},'doubleSided':True} for i,(n,_,_) in enumerate(images)]
  info=write_glb(OUT/'models'/f'{key}.glb',meshes,mats,images,[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':i,'sampler':0} for i in range(len(images))],'ITAV Agricultural Cells 01',key,ROOT)
  manifest['assets'][key]={'label':label,'state':state,'model':info}
  print(key,info['triangles'],info['bytes'])
 for p in manifest['parcels']:
  assert p['columns']>0 and p['rows']>0 and manifest['crops'][p['crop']]['variants'][p['state']] in manifest['assets']
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':build()
