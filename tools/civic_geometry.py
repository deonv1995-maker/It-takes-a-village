"""Original civic architecture and square, built from the existing material kit.
Semantic anchors mark illustrative work/social areas only, not gameplay systems."""
import math,random
import numpy as np
from architecture_geometry import Part, roof_half, floor, gable, fireplace, chimney, bench, vec
from residential_geometry import shell,roof,lean_veranda
from agriculture_geometry import collider
from production_geometry import barrel,pot,shelf,lathe,anchor

def table(p,x,z,w=1.7,d=.76,y=0):
 p.box('planks',(x,y+.86,z),(w,.12,d),(.96,.92,.81))
 for u in [-1,1]:
  for v in [-1,1]:p.beam((x+u*(w/2-.15),y,z+v*(d/2-.13)),(x+u*(w/2-.15),y+.8,z+v*(d/2-.13)),.115,.115)
 return collider(x,z,w,d)
def seat(p,x,z,w=1.7,d=.34,y=0,back=False,yaw=0):
 # Local seat faces +Z, rotate model and collision together.
 if yaw:
  q=Part();seat(q,0,0,w,d,y,back);p.add(q,(x,0,z),yaw);return collider(x,z,w,d,yaw)
 p.box('planks',(x,y+.46,z),(w,.105,d),(.82,.79,.68))
 for u in [-1,1]:
  p.beam((x+u*(w/2-.16),y,z),(x+u*(w/2-.16),y+.42,z),.15,.23)
 if back:
  for u in [-1,1]:p.beam((x+u*(w/2-.13),y+.4,z-d*.45),(x+u*(w/2-.13),y+1.,z-d*.45),.10,.09)
  p.box('planks',(x,y+.83,z-d*.45),(w,.24,.08),(.88,.85,.74))
 return collider(x,z,w,d)
def crate(p,x,y,z,w=.58,h=.53,d=.52):
 p.box('planks',(x,y+h*.5,z),(w,h,d),(.88,.83,.70))
 for v in [-1,1]:
  p.box('timber',(x,y+.08,z+v*d/2),(w+.03,.09,.06));p.box('timber',(x,y+h-.08,z+v*d/2),(w+.03,.09,.06))
  p.beam((x-w*.42,y+.10,z+v*(d/2+.03)),(x+w*.42,y+h-.10,z+v*(d/2+.03)),.065,.045)
def sack(p,x,y,z,r=.22,h=.35):
 lathe(p,'linen',(x,y,z),[(0,r*.64),(.13*h,r*.93),(.53*h,r),(.84*h,r*.82),(.96*h,r*.34),(h,r*.42)],9,(.78,.71,.53))
def loaf(p,x,y,z,r=.16):
 lathe(p,'linen',(x,y,z),[(0,r*.8),(.03,r),(.09,r*.92),(.13,r*.51),(.137,r*.03)],10,(.90,.61,.32))
 for i in [-1,0,1]:
  p.beam((x+i*r*.43,.126+y,z-r*.29),(x+i*r*.43,.135+y,z+r*.29),.013,.012,mat='linen',tint=(.97,.82,.48))
def stall(p,x,z,yaw,color,goods):
 q=Part()
 for u in [-1.3,1.3]:
  for v in [-1.35,.80]:q.beam((u,0,v),(u,2.44 if v<0 else 1.99,v),.12,.12)
 q.beam((-1.39,2.44,-1.35),(1.39,2.44,-1.35),.13,.13);q.beam((-1.39,1.99,.80),(1.39,1.99,.80),.13,.13)
 for i in range(7):
  a=-1.52+i*3.04/7;b=a+3.04/7;tint=color if i%2 else (.99,.96,.86)
  q.face('linen',[(a,2.45,-1.50),(b,2.45,-1.50),(b,1.94,1.03),(a,1.94,1.03)],tint=tint)
  q.face('linen',[(a,1.94,1.03),(b,1.94,1.03),(b,1.79,1.03),(a,1.79,1.03)],tint=tint)
 table(q,0,.44,2.55,.75);q.box('planks',(0,.43,.81),(2.52,.7,.12),(.87,.84,.71))
 for i in range(4):
  xx=-.92+.61*i
  if goods=='food':
   q.box('planks',(xx,.96,.36),(.49,.15,.49))
   for j in range(5):
    a=j*math.tau/5;lathe(q,'linen',(xx+.115*math.cos(a),1.04,.36+.115*math.sin(a)),[(0,.06),(.055,.085),(.12,.06)],6,[(.68,.37,.12),(.40,.57,.16),(.78,.46,.17)][i%3])
  elif goods=='pottery':pot(q,xx,.92,.32,.19,.28+(.10 if i%2 else 0),(.90+.02*i,.87,.73))
  else:sack(q,xx,.92,.32,.18,.29+(.09 if i%2 else 0))
 for xx in [-.80,.74]:crate(q,xx,0,-1.73,.60,.44,.52)
 p.add(q,(x,0,z),yaw)
 c,s=math.cos(yaw),math.sin(yaw);return [collider(x+s*.49,z+c*.49,2.55,.86,yaw)]+[collider(x+c*u+s*v,z-s*u+c*v,.13,.13,yaw) for u in [-1.3,1.3] for v in [-1.35,.8]]+[collider(x+c*u-s*1.73,z-s*u-c*1.73,.60,.52,yaw) for u in [-.80,.74]]
def arch_portal(p,z,y,wall_h):
 # A true arch: segmented wedge masonry around the void, packed wall above.
 r=.78;ro=.98;spring=1.64;n=12
 for x in [-.89,.89]:p.box('masonry',(x,y+spring/2,z),(.22,spring,.30),(.95,.94,.87))
 for j in range(n):
  a=j*math.pi/n;b=(j+1)*math.pi/n
  def v(rad,ang,zz):return (rad*math.cos(ang),y+spring+rad*math.sin(ang),zz)
  for zz in [z-.15,z+.15]:p.face('masonry',[v(r,a,zz),v(ro,a,zz),v(ro,b,zz),v(r,b,zz)],tint=(.92+.06*(j%2),.93,.87))
  p.face('masonry',[v(r,a,z-.15),v(r,a,z+.15),v(r,b,z+.15),v(r,b,z-.15)])
  # Close remaining front-wall panel above each arch segment (not across the void).
  x0=ro*math.cos(a);x1=ro*math.cos(b);h0=y+spring+ro*math.sin(a);h1=y+spring+ro*math.sin(b)
  for zz in [z-.13,z+.13]:p.face('masonry',[(x0,h0,zz),(x1,h1,zz),(x1,y+wall_h,zz),(x0,y+wall_h,zz)])
 return [collider(-.89,z,.22,.3),collider(.89,z,.22,.3)]
def square(p,w,d):
 rr=random.Random(1748);rows=round(d/.51)
 # Flat shared slate substrate; irregular beveled pavers sit over it. Vertices
 # stay inside the 18×22m rectangle, with a jagged last edge and dark mortar.
 p.box('masonry',(0,.008,0),(w,.016,d),(.58,.57,.50))
 for j in range(rows):
  z=-d/2+(j+.5)*d/rows;step=d/rows
  x=-w/2;start=True
  while x<w/2-.08:
   width=min(rr.uniform(.52,.87) if not start or j%2==0 else .39,w/2-x);start=False
   if width<.11:break
   cx=x+width/2;rx=width/2-.021;rz=step/2-.018;h=rr.uniform(.028,.052)
   points=[(cx-rx*.65,z-rz),(cx+rx*.67,z-rz),(cx+rx,z-rz*.57),(cx+rx,z+rz*.60),(cx+rx*.65,z+rz),(cx-rx*.65,z+rz),(cx-rx,z+rz*.54),(cx-rx,z-rz*.59)]
   a=[(u,h,v) for u,v in points];t=rr.uniform(.68,.99);tint=(t,t*rr.uniform(.94,1.01),t*rr.uniform(.87,.97));p.face('masonry',a[::-1],tint=tint)
   # small side bevels give nearby stones depth without detailed sculpt meshes.
   for q in range(8):
    u,v=points[q];uu,vv=points[(q+1)%8];p.face('masonry',[(u,.017,v),(uu,.017,vv),(uu,h,vv),(u,h,v)],tint=(t*.78,t*.77,t*.71))
   x+=width
def tavern(p,r):
 main=shell(p,r['main'],.20);coll=main['colliders'];parts=main['parts'];h=roof(p,r['main'],main);zones=[dict(x=0,z=0,width=8,depth=6,height=.2)]
 wing=shell(p,r['wing'],.2);coll+=wing['colliders'];parts+=wing['parts'];roof(p,r['wing'],wing);zones.append(dict(x=6,z=-1,width=4,depth=4,height=.2))
 cols=lean_veranda(p,main,-.7,5.0,1.48,'thatch');coll+=cols;zones.append(dict(x=-.7,z=3+.592,width=4.9,depth=1.58,height=.24))
 p.add(fireplace(),(-2.6,.2,-2.46));p.add(chimney(h+.55-(.2+1.86)),(-2.6,.2+1.86,-2.57));coll.append(collider(-2.6,-2.46,1.65,1.04));h+=.55
 # Serving bar at rear of the hall, two communal tables with benches.
 p.box('planks',(1.9,.71,-.85),(3.2,1.02,.66),(.93,.87,.72));p.box('timber',(1.9,1.28,-.85),(3.34,.12,.80));coll.append(collider(1.9,-.85,3.34,.80))
 for x in [.82,2.07,3.05]:
  barrel(p,x,.20,-2.65,.29,.62);coll.append(collider(x,-2.65,.58,.58))
 for x,z in [(-2.46,.55),(1.42,1.43)]:
  coll.append(table(p,x,z,1.65,.75,.2))
  for dz in [-.85,.85]:coll.append(seat(p,x,z+dz,1.6,.34,.2))
  for i in range(3):pot(p,x-.55+i*.55,1.12,z,.095,.16,(.9,.85,.72))
 # Kitchen workbench and storage, connecting aperture free.
 p.add(bench(),(5.65,.20,-2.45));coll.append(collider(5.65,-2.45,1.87,.65))
 # projecting carved lantern sign outside.
 p.beam((-3.37,2.42,3.04),(-3.37,2.42,4.06),.13,.13)
 for z in [3.47,3.83]:p.beam((-3.37,2.42,z),(-3.37,2.09,z),.035,.035,mat='iron')
 p.box('planks',(-3.37,1.80,3.65),(.095,.59,.67),(.85,.77,.60))
 p.box('iron',(-3.432,1.83,3.65),(.021,.37,.15),(.66,.54,.26));p.box('linen',(-3.45,1.83,3.65),(.017,.22,.13),(.98,.79,.35))
 stations=[anchor('serving-counter',1.9,-.85),anchor('common-room',0,.15),anchor('hearth',-2.6,-2.46),anchor('kitchen',5.65,-2.45)]
 # Center union 12m wide. Entrance in world-local coordinates shifts by -2m.
 for t in coll:t['x']-=2
 for t in zones:t['x']-=2
 for t in stations:t['x']-=2
 return Part().add(p,(-2,0,0)),dict(width=12,depth=6,floorHeight=.2,floorZones=zones,colliders=coll,components=parts+['terrace','hearth','serving-bar','dining-tables','kitchen'],height=h,stories=1,civic=True,stations=stations)

def build_civic(key,r):
 k=r['kind'];p=Part();fy=.2;coll=[];zones=[];stations=[];parts=[];h=3.0
 if k=='tavern':return tavern(p,r)
 if k=='square':
  w,d=r['width'],r['depth'];square(p,w,d)
  return p,dict(width=w,depth=d,floorHeight=.052,floorZones=[dict(x=0,z=0,width=w,depth=d,height=.052)],colliders=[],components=['flagstones'],height=.052,stories=1,civic=True,stations=[])
 if k=='market':
  w,d=8.5,7.5
  for x,z,yaw,col,goods in [(-2.52,-1.80,0,(.68,.32,.20),'food'),(2.52,-1.80,0,(.29,.47,.44),'pottery'),(-2.52,1.78,math.pi,(.66,.50,.24),'dry-goods')]:
   coll+=stall(p,x,z,yaw,col,goods);stations.append(anchor('market-stall-'+goods,x,z))
  # open area opposite third stall reserved for carts and future market expansion.
  crate(p,3.0,0,2.32,.72,.58,.62);sack(p,2.48,0,2.46,.26,.45);barrel(p,3.48,0,2.32,.30,.62);coll.append(collider(3.0,2.32,1.55,.84))
  parts=['market-stalls','awnings','produce','pottery','dry-goods'];h=2.50;zones=[dict(x=0,z=0,width=w,depth=d,height=0)]
 else:
  b=shell(p,r,fy);coll=b['colliders'];parts=b['parts'];w,d=b['w'],b['d'];h=roof(p,r,b);zones=[dict(x=0,z=0,width=w,depth=d,height=fy)]
  if k=='trading':
   # Counter across one open bay, other bays/door stay traversable.
   p.add(bench(),(-2.9,fy,1.42));coll.append(collider(-2.9,1.47,1.87,.86))
   p.box('planks',(-2.9,fy+.46,1.83),(1.7,.86,.15),(.89,.83,.68))
   for i in range(3):pot(p,-3.4+i*.5,fy+1.02,1.42,.12,.22)
   for x in [-2.9,1.70]:
    shelf(p,x,-2.48,1.65)
    for j in range(3):sack(p,x-.54+j*.54,fy+.35,-2.48,.18,.32);pot(p,x-.54+j*.54,fy+.94,-2.48,.15,.26)
    coll.append(collider(x,-2.48,1.65,.43))
   for i in range(3):crate(p,2.35,fy,i*.58-.95,.72,.6,.52)
   barrel(p,2.78,fy,1.2,.32,.65);coll.append(collider(2.35,-.37,.75,1.72));coll.append(collider(2.78,1.2,.64,.64))
   stations=[anchor('trade-counter',-2.9,1.42),anchor('goods-storage',1.70,-2.48),anchor('cargo-drop',0,-.6)]
  elif k=='bakery':
   # Stone oven body with clay dome, genuine recessed hearth opening.
   x=-1.87;z=-1.1
   for u in [-.65,.65]:p.box('masonry',(x+u,fy+.48,z),(.45,.96,1.45))
   p.box('masonry',(x,fy+.31,z-.52),(.86,.62,.55));p.box('masonry',(x,fy+.77,z-.50),(.92,.21,.62))
   p.box('masonry',(x,fy+.96,z),(1.75,.24,1.50))
   lathe(p,'ceramic',(x,fy+1.07,z),[(0,.80),(.25,.81),(.54,.63),(.77,.32),(.82,.12)],14,(.72,.60,.49))
   # a clear upper chimney, dark mouth at front in stone framing.
   p.add(chimney(h+.55-(fy+1.80)),(x,fy+1.80,z-.18));h+=.55
   coll.append(collider(x,z,1.75,1.50));p.add(bench(),(1.79,fy,-1.38));coll.append(collider(1.79,-1.38,1.87,.65))
   shelf(p,1.95,.28,1.32)
   for y in [.36,.94,1.49]:
    for i in range(3):loaf(p,1.53+i*.42,fy+y,.28,.14)
   coll.append(collider(1.95,.28,1.32,.43))
   for i in range(4):loaf(p,1.08+i*.45,fy+1.0,-1.38,.16)
   stations=[anchor('baking-oven',x,z),anchor('kneading-table',1.79,-1.38),anchor('bread-shelves',1.95,.28)]
  elif k=='hall':
   # Distinct cross-gabled council entrance rather than attached lean roof.
   for x in [-1.43,1.43]:
    p.box('masonry',(x,.24,5.32),(.38,.48,.38));p.beam((x,.48,5.32),(x,2.98,5.32),.22,.22);coll.append(collider(x,5.32,.38,.38))
   p.beam((-1.57,2.95,5.32),(1.57,2.95,5.32),.22,.20)
   for side in [-1,1]:p.add(roof_half('shingle',1.88,1.13,2.0,-side),(side*1.88,2.96,4.84))
   p.add(gable(3.1,.90,'plaster',.07),(0,2.97,5.73))
   p.box('masonry',(0,.12,4.67),(3.28,.24,1.58));zones.append(dict(x=0,z=4.67,width=3.28,depth=1.58,height=.24))
   p.box('masonry',(0,.064,5.67),(3.34,.13,.46));p.box('masonry',(0,.12,5.48),(3.32,.18,.44))
   # Council dais includes a full circulation aisle behind the councillors.
   # Furniture, collision and work anchors use the same dimensions.
   table_z=-1.55;chair_z=table_z-.8;lectern_z=-.50
   dais_back=-d/2+.15;dais_front=-.77;dais_z=(dais_back+dais_front)/2;dais_depth=dais_front-dais_back
   p.box('planks',(0,.33,dais_z),(6.80,.26,dais_depth));zones.append(dict(x=0,z=dais_z,width=6.80,depth=dais_depth,height=.46))
   coll.append(table(p,0,table_z,3.91,.86,.46))
   for x in [-1.37,0,1.37]:coll.append(seat(p,x,chair_z,.84,.34,.46,True))
   for x in [-2.57,2.57]:
    for z in [.35,1.60,2.85]:coll.append(seat(p,x,z,2.24,.40,fy,True,math.pi))
   p.box('planks',(0,1.07,lectern_z),(.69,.16,.49));p.beam((0,fy,lectern_z),(0,.99,lectern_z),.16,.25);coll.append(collider(0,lectern_z,.69,.49))
   stations=[anchor('council-table',0,table_z),anchor('speaker-lectern',0,lectern_z),anchor('public-seating',2.57,1.60)]
  elif k=='chapel':
   coll+=arch_portal(p,d/2,fy,r['wallHeight'])
   # Open belfry above the ridge with square shingled spire.
   z=-1.62;lower=h-.68;top=h+1.30
   p.box('planks',(0,lower,z),(1.76,.22,1.76),(.81,.77,.66))
   for x in [-.77,.77]:
    for zz in [z-.77,z+.77]:p.beam((x,lower,zz),(x,top,zz),.20,.20)
   for zz in [z-.77,z+.77]:
    p.beam((-.84,top,zz),(.84,top,zz),.20,.20);p.beam((-.77,lower+.3,zz),(-.39,lower+.69,zz),.12,.12);p.beam((.77,lower+.3,zz),(.39,lower+.69,zz),.12,.12)
   for x in [-.77,.77]:p.beam((x,top,z-.84),(x,top,z+.84),.20,.20)
   for side in [-1,1]:p.add(roof_half('shingle',1.06,1.42,2.1,-side),(side*1.06,top,z))
   for zz in [z-.85,z+.85]:p.add(gable(1.78,1.30,'planks',.05),(0,top,zz))
   p.beam((0,top+1.42,z),(0,top+1.87,z),.075,.075,mat='iron')
   p.beam((-.21,top+1.70,z),(.21,top+1.70,z),.075,.075,mat='iron')
   p.beam((-.79,top-.18,z),(.79,top-.18,z),.13,.14)
   lathe(p,'iron',(0,lower+.22,z),[(0,.46),(.06,.47),(.18,.34),(.57,.21),(.62,.11),(.74,.09)],14,(.79,.61,.34),False)
   h=top+1.87
   # Move the altar forward, opening a continuous vestry-side passage.
   altar_z=-2.10;altar_width=1.78;altar_depth=.87
   for x in [-1.57,1.57]:
    for zz in [-.55,.60,1.75,2.90]:coll.append(seat(p,x,zz,1.86,.42,fy,True,math.pi))
   platform_back=-d/2+.15;platform_front=-.96;platform_z=(platform_back+platform_front)/2;platform_depth=platform_front-platform_back
   p.box('masonry',(0,.32,platform_z),(4.80,.25,platform_depth));zones.append(dict(x=0,z=platform_z,width=4.80,depth=platform_depth,height=.445))
   p.box('masonry',(0,.88,altar_z),(1.55,.88,.68));p.box('masonry',(0,1.37,altar_z),(altar_width,.16,altar_depth));coll.append(collider(0,altar_z,altar_width,altar_depth))
   for x in [-.56,.56]:p.box('linen',(x,1.53,altar_z),(.08,.18,.08),(.98,.94,.74))
   stations=[anchor('altar',0,altar_z),anchor('pews',1.57,.60),anchor('bell-tower',0,z)]
  parts+=['civic-furnishings']
 return p,dict(width=w,depth=d,floorHeight=0 if k=='market' else fy,floorZones=zones,colliders=coll,components=parts,height=h,stories=1,civic=True,stations=stations)
