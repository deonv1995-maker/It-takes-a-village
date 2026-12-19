"""Produce distinctive residential assemblies using the original architecture kit.
No gameplay logic; local coordinates in metres, +Z is building front.
"""
import math
import numpy as np
from architecture_geometry import Part, BAY, WALL_H, wall, foundation, floor, door, roof_half, gable, fireplace, chimney, vec, unit

def resize_y(src,factor):
 p=Part()
 for name,m in src.meshes.items():
  d=p.meshes[name]
  for v,n,uv,c in zip(m.p,m.n,m.uv,m.c):d.vert(vec(v[0],v[1]*factor,v[2]),unit(vec(n[0],n[1]/factor,n[2])),uv,c)
  d.i.extend(m.i)
 return p

def step():
 p=Part();p.box('masonry',(0,.065,.23),(1.38,.13,.48));p.box('masonry',(0,.147,.04),(1.38,.14,.43));return p

def shell(p,r,fy,ground=True):
 w=r['widthBays']*BAY;d=r['depthBays']*BAY;h=r['wallHeight'];ox=r.get('x',0);oz=r.get('z',0);coll=[];parts=[]
 p.add(floor(w,d),(ox,fy,oz));parts.append('floor')
 for side,count,yaw,cx,cz in [('front',r['widthBays'],0,ox,oz+d/2),('back',r['widthBays'],math.pi,ox,oz-d/2),('left',r['depthBays'],-math.pi/2,ox-w/2,oz),('right',r['depthBays'],math.pi/2,ox+w/2,oz)]:
  assert len(r['walls'][side])==count
  c,s=math.cos(yaw),math.sin(yaw)
  for j,kind in enumerate(r['walls'][side]):
   if kind=='none':continue
   u=(j-(count-1)/2)*BAY;x=cx+c*u;z=cz-s*u;shape='doorway' if kind=='passage' else kind
   p.add(resize_y(wall(shape,r['fill']),h/WALL_H),(x,fy,z),yaw);parts.append('wall-'+shape)
   if ground:
    p.add(foundation(BAY,.43,.59),(x,fy+r.get('foundationOffset',0),z),yaw)
    intervals=[(-1,1)] if shape not in ('doorway','open') else ([(-1,-.53),(.53,1)] if shape=='doorway' else [(-1,-.84),(.84,1)])
    for a,b in intervals:
     q=(a+b)*.5
     coll.append(dict(x=round(x+c*q,5),z=round(z-s*q,5),halfX=round((b-a)/2,5),halfZ=.13,yaw=yaw))
    if kind=='doorway':
     a=math.pi*.48;u=-.53+math.cos(a)*.515;v=-math.sin(a)*.515
     p.add(resize_y(door(),h/WALL_H),(x+c*u+s*v,fy,z-s*u+c*v),yaw+a);p.add(step(),(x,fy-.20,z),yaw);parts.append('door')
 return {'x':ox,'z':oz,'w':w,'d':d,'y':fy,'ey':fy+h,'colliders':coll,'parts':parts}

def end_gable(width,peak,offset,left_edge,right_edge,fill):
 p=Part();half=width/2
 for z in [-.09,.09]:
  points=[vec(-half,0,z),vec(half,0,z),vec(half,right_edge,z),vec(offset,peak,z),vec(-half,left_edge,z)]
  p.face(fill,points if z>0 else points[::-1],tint=(.95,.94,.89))
  for a,b in [((-half,0,z),(half,0,z)),((-half,left_edge,z),(offset,peak,z)),((offset,peak,z),(half,right_edge,z)),((offset,0,z),(offset,peak,z))]:p.beam(a,b,.145,.14)
  for x in [-half*.53,half*.53]:p.beam((x,0,z),(offset,peak*.76,z),.12,.12)
 return p

def roof(p,r,b):
 axis=r['roofAxis'];ry=math.pi/2 if axis=='x' else 0
 # Local roof coordinates: X across slope, Z along ridge. An X-axis
 # ridge uses 90 degrees Y rotation, so its cross-axis is world -Z.
 width=b['d'] if axis=='x' else b['w'];length=b['w'] if axis=='x' else b['d']
 over=.43;rise=r['rise'];offset=-r.get('ridgeOffset',0) if axis=='x' else r.get('ridgeOffset',0)
 def place(x,y,z):return (b['x']+math.cos(ry)*x+math.sin(ry)*z,y,b['z']-math.sin(ry)*x+math.cos(ry)*z)
 n=round(length/BAY)
 for s in [-1,1]:
  eave=s*(width/2+over);run=abs(offset-eave)
  for j in range(n):
   extension=.36 if j in (0,n-1) else 0
   z=(j-(n-1)/2)*BAY+(-.18 if j==0 else .18 if j==n-1 else 0)
   p.add(roof_half(r['roof'],run,rise,BAY+extension,-s),place(eave,b['ey'],z),ry)
 left=max(.05,rise*(over/(width/2+over+offset))-.05);right=max(.05,rise*(over/(width/2+over-offset))-.05)
 gp=end_gable(width,rise-.045,offset,left,right,r['fill'])
 for z in [-length/2,length/2]:
  # Frames are double-sided; keep the asymmetric polygon aligned on both ends.
  p.add(gp,place(0,b['ey']-.015,z),ry)
 p.beam(place(offset,b['ey']+rise+.035,-length/2-.43),place(offset,b['ey']+rise+.035,length/2+.43),.18,.18)
 for z in [-length/2-.28,length/2+.28]:
  for s in [-1,1]:
   p.beam(place(offset+s*.43,b['ey']+rise-.24,z),place(offset-s*.10,b['ey']+rise+.15,z),.115,.115)
 return b['ey']+rise

def lean_veranda(p,b,center,span,run,kind='shingle'):
 z=b['z']+b['d']/2;posts=[center-span/2+.13,center+span/2-.13]
 # An extra support between bays, deliberately clear of the door.
 if span>4.2:posts.append(center+span*.19)
 for x in posts:
  p.beam((x,0,z+run-.21),(x,2.19,z+run-.21),.16,.16)
  p.beam((x,1.61,z+run-.21),(x,2.19,z+run-.77),.11,.11)
 p.beam((center-span/2,2.17,z+run-.21),(center+span/2,2.17,z+run-.21),.17,.18)
 p.add(roof_half(kind,run,.58,span,1),(center,2.23,z+run),math.pi/2)
 p.box('planks',(center,.12,z+run*.4),(span-.10,.24,run+.10),(.85,.82,.75))
 return [dict(x=x,z=z+run-.21,halfX=.09,halfZ=.09,yaw=0) for x in posts]

def build_residence(key,r):
 p=Part();fy=.20;main=shell(p,r['main'],fy);coll=main['colliders'][:];parts=main['parts'][:];zones=[dict(x=main['x'],z=main['z'],width=main['w'],depth=main['d'],height=fy)]
 bounds=[(-main['w']/2,main['w']/2,-main['d']/2,main['d']/2)];peak=0
 if r['kind']=='manor':
  upper=shell(p,r['upper'],main['ey']+.04,ground=False);parts+=upper['parts'];peak=roof(p,r['upper'],upper)
  # Horizontal timber belt and short supporting corbels articulate the real upper storey.
  for z in [-main['d']/2,main['d']/2]:
   p.beam((-main['w']/2,main['ey'],z),(main['w']/2,main['ey'],z),.24,.24)
  for x in np.linspace(-main['w']/2+.25,main['w']/2-.25,6):
   p.beam((x,main['ey']-.37,main['d']/2-.07),(x,main['ey']+.02,main['d']/2+.27),.16,.17)
  # Two posts and cross-gabled portico at the central entrance.
  for x in [-1.13,1.13]:
   p.box('masonry',(x,.27,main['d']/2+1.22),(.38,.54,.38))
   p.beam((x,.54,main['d']/2+1.22),(x,2.50,main['d']/2+1.22),.21,.21)
   coll.append(dict(x=x,z=main['d']/2+1.22,halfX=.19,halfZ=.19,yaw=0))
  for side in [-1,1]:p.add(roof_half('shingle',1.52,.94,1.92,-side),(side*1.52,2.52,main['d']/2+.88))
  p.add(gable(2.48,.80,'plaster',.07),(0,2.53,main['d']/2+1.71))
  p.beam((0,3.48,main['d']/2-.1),(0,3.48,main['d']/2+1.92),.17,.17)
  p.box('masonry',(0,.11,main['d']/2+.65),(2.72,.22,1.45))
  zones.append(dict(x=0,z=main['d']/2+.65,width=2.72,depth=1.45,height=.22))
  for hx in [-main['w']*.32,main['w']*.32]:
   hz=-main['d']/2+.48;p.add(fireplace(),(hx,fy,hz));p.add(chimney(peak+.58-(fy+1.86)),(hx,fy+1.86,hz-.11))
   coll.append(dict(x=hx,z=hz,halfX=.83,halfZ=.48,yaw=0))
  parts+=['fireplace','chimney','fireplace','chimney']
 else:
  peak=roof(p,r['main'],main)
  if r.get('hearth'):
   hx=-main['w']*.28;hz=-main['d']/2+.46;p.add(fireplace(),(hx,fy,hz));p.add(chimney(peak+.60-(fy+1.86)),(hx,fy+1.86,hz-.11));parts+=['fireplace','chimney'];coll.append(dict(x=hx,z=hz,halfX=.83,halfZ=.48,yaw=0))
  if r.get('veranda'):
   coll+=lean_veranda(p,main,-.7,5.0,1.40);parts+=['post','roof-shingle','floor']
   zones.append(dict(x=-.7,z=main['d']/2+.56,width=4.9,depth=1.50,height=.24))
  if 'wing' in r:
   wing=shell(p,r['wing'],fy);coll+=wing['colliders'];parts+=wing['parts'];roof(p,r['wing'],wing)
   zones.append(dict(x=wing['x'],z=wing['z'],width=wing['w'],depth=wing['d'],height=fy))
   bounds.append((wing['x']-wing['w']/2,wing['x']+wing['w']/2,wing['z']-wing['d']/2,wing['z']+wing['d']/2))
 # Center the union footprint. Collision and room footprints share the same local origin.
 x0=min(a[0] for a in bounds);x1=max(a[1] for a in bounds);z0=min(a[2] for a in bounds);z1=max(a[3] for a in bounds);cx=(x0+x1)/2;cz=(z0+z1)/2
 centered=Part().add(p,(-cx,0,-cz))
 for t in coll:t['x']-=cx;t['z']-=cz
 for t in zones:t['x']-=cx;t['z']-=cz
 return centered,dict(width=x1-x0,depth=z1-z0,floorHeight=fy,floorZones=zones,colliders=coll,components=parts,height=peak+.65,stories=2 if r['kind']=='manor' else 1,residential=True)
