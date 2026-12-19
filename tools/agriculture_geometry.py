"""Farm architecture: shared construction components, bespoke agricultural silhouettes.
Coordinates in metres, Y-up and +Z facing the entrance. No simulation state.
"""
import math
import numpy as np
from architecture_geometry import Part, roof_half, floor, gable, foundation, fence, vec, unit
from residential_geometry import shell,roof

def collider(x,z,w,d,yaw=0):return dict(x=x,z=z,halfX=w/2,halfZ=d/2,yaw=yaw)

def trough(p,x,z,length=2.4):
 p.box('planks',(x,.23,z),(length,.12,.58),(.72,.73,.64))
 for s in [-1,1]:
  p.box('planks',(x,.43,z+s*.28),(length,.38,.10),(.82,.78,.70))
  p.box('planks',(x+s*(length/2-.05),.43,z),(.10,.38,.60),(.82,.78,.70))
  p.beam((x+s*(length*.38),0,z),(x+s*(length*.38),.22,z),.12,.42)
 return collider(x,z,length,.60)

def enclosure(p,w,d,cy,kind='timber',gate=1.6,back_gap=0):
 """Fence centred at (0,cy); front entrance remains physically open."""
 boxes=[];posts=set()
 def side(a,b):
  dx=b[0]-a[0];dz=b[1]-a[1];length=math.hypot(dx,dz);x=(a[0]+b[0])/2;z=(a[1]+b[1])/2;yaw=math.atan2(-dz,dx)
  if kind=='masonry':
   p.box('masonry',(x,.37,z),(length,.74,.43),(.92,.93,.86),yaw)
   p.box('masonry',(x,.77,z),(length+.025,.13,.51),(.99,.98,.95),yaw)
  else:
   for y in [.37,.85]:p.beam((a[0],y,a[1]),(b[0],y+.025,b[1]),.11,.13)
   n=max(1,round(length/1.55))
   for i in range(n+1):
    q=i/n;xx=a[0]+dx*q;zz=a[1]+dz*q;key=(round(xx,4),round(zz,4))
    if key not in posts:posts.add(key);p.beam((xx,-.08,zz),(xx,1.16,zz),.15,.16)
  boxes.append(collider(x,z,length,.43 if kind=='masonry' else .17,yaw))
 front=cy+d/2;back=cy-d/2
 for a,b in [((-w/2,front),(-gate/2,front)),((gate/2,front),(w/2,front)),((-w/2,front),(-w/2,back)),((w/2,front),(w/2,back))]:side(a,b)
 if not back_gap:side((-w/2,back),(w/2,back))
 elif back_gap<w:
  side((-w/2,back),(-back_gap/2,back));side((back_gap/2,back),(w/2,back))
 return boxes

def lean_shed(p,w,d,z,h=2.1,mat='planks',roofmat='thatch'):
 """Open-front shed with sloped roof, rear and solid side walls."""
 back=z-d/2;front=z+d/2;rise=.70;coll=[]
 p.box(mat,(0,(h+rise)/2,back),(w,h+rise,.17),(.88,.87,.80));coll.append(collider(0,back,w,.17))
 for x in [-w/2,w/2]:
  p.face(mat,[(x,0,back),(x,0,front),(x,h,front),(x,h+rise,back)],tint=(.90,.88,.79))
  for zz,hh in [(back,h+rise),(front,h)]:p.beam((x,0,zz),(x,hh,zz),.18,.18)
  p.beam((x,h+rise,back),(x,h,front),.18,.15)
  coll.append(collider(x,z,.20,d))
 p.beam((-w/2,h,front),(w/2,h,front),.20,.19)
 p.add(roof_half(roofmat,d+.5,rise,w+.65,1),(0,h-.08,front+.25),math.pi/2)
 return coll,h+rise+.1

def octagon_mill(p):
 n=8;phase=math.pi/8;levels=[(0,2.42),(3.0,2.12),(5.6,1.72)];ring=lambda r,i:vec(r*math.cos(phase+math.tau*i/n),0,r*math.sin(phase+math.tau*i/n))
 coll=[]
 for k in range(n):
  a=ring(levels[0][1],k);b=ring(levels[0][1],k+1);c=ring(levels[1][1],k);d=ring(levels[1][1],k+1);e=ring(levels[2][1],k);f=ring(levels[2][1],k+1)
  # Side 1 is front (+Z), split around genuine doorway.
  def point(q,u,v):return a*(1-q)+b*q+vec(0,u,0)+v
  if k==1:
   lo=.25;hi=.75
   for l,r in [(0,lo),(hi,1)]:
    p.face('masonry',[a*(1-l)+b*l,a*(1-r)+b*r,c*(1-r)+d*r+vec(0,3,0),c*(1-l)+d*l+vec(0,3,0)])
    aa=a*(1-l)+b*l;bb=a*(1-r)+b*r;mid=(aa+bb)/2
    coll.append(collider(float(mid[0]),float(mid[2]),float(np.linalg.norm(bb-aa)),.23,math.atan2(-(bb-aa)[2],(bb-aa)[0])))
   p.face('masonry',[a*(1-lo)+b*lo+vec(0,2.05,0),a*(1-hi)+b*hi+vec(0,2.05,0),c*(1-hi)+d*hi+vec(0,3,0),c*(1-lo)+d*lo+vec(0,3,0)])
   for q in [lo,hi]:
    v=a*(1-q)+b*q;p.beam(v,v+vec(0,2.1,0),.18,.22)
   z=float((a[2]+b[2])/2);p.beam((-.49,2.12,z),(.49,2.12,z),.22,.23)
  else:
   p.face('masonry',[a,b,d+vec(0,3,0),c+vec(0,3,0)],tint=(.91,.94,.91))
   mid=(a+b)/2;coll.append(collider(float(mid[0]),float(mid[2]),float(np.linalg.norm(b-a)),.25,math.atan2(-(b-a)[2],(b-a)[0])))
  p.face('masonry',[c+vec(0,3,0),d+vec(0,3,0),f+vec(0,5.6,0),e+vec(0,5.6,0)],tint=(.90,.92,.88))
  p.beam(e+vec(0,5.55,0),f+vec(0,5.55,0),.20,.20)
  a2=ring(2.02,k)+vec(0,5.59,0);b2=ring(2.02,k+1)+vec(0,5.59,0);tip=vec(0,7.43,0)
  p.face('shingle',[a2,b2,tip],uv=[[0,0],[1.2,0],[.6,-1.5]],tint=(.86,.88,.88))
  p.beam(a2,tip,.105,.10)
 # Sail mounting on front of tower. Open lattice on outer third and cream sailcloth panels.
 hub=vec(0,5.5,2.33);p.beam((0,5.5,1.48),hub+vec(0,0,.25),.41,.41)
 for j in range(4):
  a=.36+j*math.pi/2;d=vec(math.sin(a),math.cos(a),0);u=vec(math.cos(a),-math.sin(a),0)
  p.beam(hub,hub+d*4.03,.15,.21)
  for side in [-1,1]:p.beam(hub+d*.66+u*side*.47,hub+d*4.03+u*side*.47,.09,.085)
  for r in np.linspace(.66,4.03,11):p.beam(hub+d*r-u*.47,hub+d*r+u*.47,.065,.075)
  for r in np.linspace(.76,3.12,7):
   l=hub+d*r-u*.44;rr=hub+d*r+u*.44
   p.face('plaster',[l,rr,rr+d*.32,l+d*.32],tint=(.99,.97,.90))
 p.box('timber',hub+vec(0,0,.14),(.50,.50,.47),(.73,.75,.68))
 return coll

def build_farm(key,r):
 p=Part();k=r['kind'];fy=.20;coll=[];zones=[];parts=[];h=0
 if k in ('barn','stable','cowshed'):
  b=shell(p,r,fy);coll=b['colliders'];parts=b['parts'];w,d=b['w'],b['d'];h=roof(p,r,b)
  zones=[dict(x=0,z=0,width=w,depth=d,height=fy)]
  if k=='barn':
   # 4m cart-sized bay; doors shown fixed open against facade.
   p.beam((-2,2.98,d/2),(2,2.98,d/2),.21,.25)
   p.box('planks',(0,3.29,d/2),(4,.56,.17))
   for x in [-2.85,2.85]:
    p.box('planks',(x,1.47,d/2+.17),(1.72,2.72,.13),(.78,.75,.63))
    for y in [.45,2.42]:p.beam((x-.82,y,d/2+.25),(x+.82,y,d/2+.25),.15,.10)
    p.beam((x-.75,.49,d/2+.26),(x+.75,2.38,d/2+.26),.13,.10)
   for x in [-w/2+.48,w/2-.48]:
    p.beam((x,0,-d/2+.55),(x,2.85,-d/2+.55),.21,.21)
   p.box('planks',(0,2.72,-d/2+1.1),(w-.4,.19,2.2),(.79,.78,.70))
  else:
   coll.append(trough(p,0,-d/2+.53,w-.48))
   for x in ([-1,1] if k=='stable' else [-2,0,2]):
    p.box('planks',(x,.69,-.80),(.11,1.12,2.05),(.80,.77,.69));p.beam((x,0,.24),(x,1.42,.24),.16,.16)
    coll.append(collider(x,-.80,.16,2.05))
   if k=='stable':
    p.box('planks',(0,2.62,-1.10),(w-.30,.18,1.75));p.box('planks',(0,3.6,d/2+.045),(1.00,.92,.09),(.57,.55,.45))
    for x in [-.56,.56]:p.beam((x,3.1,d/2+.10),(x,4.10,d/2+.10),.13,.12)
 elif k=='windmill':
  coll=octagon_mill(p);w=d=5.1;h=9.6
  p.add(floor(3.15,3.15),(0,fy,0));zones=[dict(x=0,z=0,width=3.15,depth=3.15,height=fy)];parts=['masonry-tower','timber-sails']
 elif k=='coop':
  w=4.4;d=5.7;back=-1.5
  for x in [-1.14,1.14]:
   for z in [back-.82,back+.82]:p.beam((x,0,z),(x,.70,z),.15,.15)
  p.add(floor(2.6,1.9),(0,.73,back));p.box('planks',(0,1.45,back-.88),(2.6,1.44,.15))
  for x in [-1.22,1.22]:p.box('planks',(x,1.45,back),(.15,1.44,1.8))
  for x in [-.83,.83]:p.box('planks',(x,1.45,back+.88),(.87,1.44,.15))
  p.box('planks',(0,1.93,back+.88),(.83,.47,.14));p.box('planks',(-1.48,1.02,back),(.52,.62,1.27))
  for s in [-1,1]:p.add(roof_half('shingle',1.52,.76,2.34,-s),(s*1.52,2.16,back))
  for z in [back-.9,back+.9]:p.add(gable(2.6,.67,'planks',.06),(0,2.15,z))
  p.face('planks',[(-.39,.05,1.18),(.39,.05,1.18),(.39,.73,back+.9),(-.39,.73,back+.9)])
  for z in np.linspace(back+.98,1.10,8):p.beam((-.38,.05+(.73-.05)*(1.18-z)/(1.18-back-.9),z),(.38,.05+(.73-.05)*(1.18-z)/(1.18-back-.9),z),.07,.055)
  coll=enclosure(p,w,3.85,.70,gate=1.45,back_gap=2.6);coll.append(collider(0,back,2.6,1.9));h=2.92;parts=['raised-coop','nesting-box','ramp','run']
 elif k=='pigsty':
  w=6;d=6;coll,h=lean_shed(p,w,2.5,-1.75,1.96,'planks','thatch')
  coll+=enclosure(p,w,3.5,1.25,gate=1.65,back_gap=w);coll.append(trough(p,-1.64,.13,2.15));parts=['lean-to','pen','trough']
 else:
  w=8;d=7.0;coll=enclosure(p,w,d,0,'masonry',2.05)
  inner,h=lean_shed(p,4.0,2.28,-2.25,2.05,'masonry','thatch');coll+=inner;parts=['stone-enclosure','lambing-shelter']
 return p,dict(width=w,depth=d,floorHeight=fy if zones else 0,floorZones=zones if zones else [dict(x=0,z=0,width=w,depth=d,height=0)],colliders=coll,components=parts,height=h,stories=1,agricultural=True)
