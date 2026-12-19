"""Infrastructure art on the shared metre-scale kit. Snap anchors and floor
surfaces are geometry metadata, not build placement or gameplay rules."""
import math,random
from architecture_geometry import Part,roof_half,floor,gable
from residential_geometry import shell,roof
from agriculture_geometry import collider
from production_geometry import barrel,shelf,anchor,lathe
from civic_geometry import crate,sack

def zone(x,z,w,d,h,rise=0):
 q=dict(x=x,z=z,width=w,depth=d,height=h)
 if rise:q['riseZ']=rise
 return q

def ramp(p,w,z0,z1,y0,y1,mat='planks',thickness=.14,tint=(.91,.87,.77)):
 # Real sloped prism with coincident top and floor metadata.
 x=w/2
 a=[(-x,y0,z0),(-x,y1,z1),(x,y1,z1),(x,y0,z0)]
 b=[(u,y-thickness,v) for u,y,v in a]
 p.face(mat,a,tint=tint);p.face(mat,b[::-1],tint=tint)
 for i in range(4):j=(i+1)%4;p.face(mat,[a[i],b[i],b[j],a[j]],tint=tint)
 return zone(0,(z0+z1)/2,w,z1-z0,(y0+y1)/2,y1-y0)

def plank_run(p,w,z0,z1,y0,y1):
 # Individually coloured boards, only a few dozen per model.
 n=math.ceil((z1-z0)/.32)
 for i in range(n):
  a=z0+(z1-z0)*i/n;b=z0+(z1-z0)*(i+1)/n
  ya=y0+(y1-y0)*i/n;yb=y0+(y1-y0)*(i+1)/n
  tint=.81+.18*((i*7)%13)/12
  ramp(p,w,a+.006,b-.006,ya,yb,tint=(tint,tint*.97,tint*.88))
 return zone(0,(z0+z1)/2,w,z1-z0,(y0+y1)/2,y1-y0)

def deck_height(z,high):
 return high if abs(z)<=7 else .055+(high-.055)*(9-abs(z))/2

def bridge(p,r,stone):
 w,d=r['width'],r['depth'];high=.68 if stone else .30;coll=[];zones=[]
 for a,b in [(-9,-7),(-7,7),(7,9)]:
  h0,h1=deck_height(a,high),deck_height(b,high)
  zones.append(ramp(p,w,a,b,h0,h1,'masonry',.20) if stone else plank_run(p,w,a,b,h0,h1))
 if stone:
  # Three barrel vaults. Arch-shaped intrados and stone wedge voussoirs
  # leave actual openings under the deck, with solid spandrels above.
  for center,rx,rz in [(-4.65,2.18,1.17),(0,2.30,1.24),(4.65,2.18,1.17)]:
   spring=-1.0;outerx=rx+.27;outery=rz+.28
   for j in range(14):
    a=math.pi*j/14;b=math.pi*(j+1)/14
    def v(x,radx,rady,ang):return (x,spring+rady*math.sin(ang),center+radx*math.cos(ang))
    for x in [-w/2,w/2]:
     points=[v(x,rx,rz,a),v(x,rx,rz,b),v(x,outerx,outery,b),v(x,outerx,outery,a)]
     p.face('masonry',points,tint=(.78+.11*(j%3)/2,.78+.11*(j%3)/2,.72+.08*(j%3)/2))
     q=[v(x,outerx,outery,a),v(x,outerx,outery,b)]
     p.face('masonry',[q[0],q[1],(x,high-.15,q[1][2]),(x,high-.15,q[0][2])],tint=(.94,.93,.87))
    p.face('masonry',[v(-w/2,rx,rz,a),v(w/2,rx,rz,a),v(w/2,rx,rz,b),v(-w/2,rx,rz,b)],tint=(.71,.71,.65))
   # spring line piers / wide piers between spans
  for z in [-7,-2.34,2.34,7]:
   p.box('masonry',(0,-.98,z),(w+.035,2.92,.44),(.8,.79,.72))
   for x in [-w/2-.14,w/2+.14]:
    p.box('masonry',(x,-.77,z),(.36,1.3,.82),(.86,.83,.76))
  for a,b in [(-9,-7),(7,9)]:
   ya,yb=deck_height(a,high)-.12,deck_height(b,high)-.12
   x=w/2;top=[(-x,ya,a),(-x,yb,b),(x,yb,b),(x,ya,a)];bottom=[(u,-1.48,v) for u,y,v in top]
   for i in range(4):
    j=(i+1)%4;p.face('masonry',[top[i],bottom[i],bottom[j],top[j]],tint=(.84,.82,.76))
   p.face('masonry',bottom[::-1],tint=(.72,.71,.65))
  for x in [-w/2+.18,w/2-.18]:
   for a,b in [(-9,-7),(-7,7),(7,9)]:
    z=(a+b)/2
    # A parapet follows the deck profile.
    q=Part();ramp(q,.34,a,b,deck_height(a,high)+.73,deck_height(b,high)+.73,'masonry',.73,(.88,.87,.81))
    ramp(q,.43,a,b,deck_height(a,high)+.81,deck_height(b,high)+.81,'masonry',.10,(.95,.94,.87));p.add(q,(x,0,0))
   coll.append(collider(x,0,.43,18))
 else:
  for z in [-6,-2,2,6]:
   for x in [-1.18,1.18]:
    p.beam((x,-2.2,z),(x,high-.14,z),.27,.29)
   p.beam((-1.45,high-.22,z),(1.45,high-.22,z),.25,.28)
   p.beam((-1.18,-1.25,z),(1.18,-.06,z),.18,.18)
  for x in [-1.24,1.24]:
   p.beam((x,.10,-8.9),(x,.10,8.9),.22,.24)
   for z in [-8,-4,0,4,8]:p.beam((x,-.91,z),(x,.10,min(8.7,z+3.6)),.13,.17)
  for x in [-w/2+.14,w/2-.14]:
   positions=[-9,-7,-5,-3,-1,1,3,5,7,9]
   for z in positions:
    h=deck_height(z,high);p.beam((x,h,z),(x,h+1,z),.15,.15)
   for a,b in zip(positions,positions[1:]):
    for h in [.48,.92]:p.beam((x,deck_height(a,high)+h,a),(x,deck_height(b,high)+h,b),.14,.13)
   coll.append(collider(x,0,.16,18))
 return dict(width=w,depth=d,height=high+1,floorHeight=high,floorZones=zones,colliders=coll,stations=[anchor('crossing',0,0)],connections=[dict(x=0,z=-9,y=.055,yaw=math.pi),dict(x=0,z=9,y=.055,yaw=0)])

def stake(p,x,z,h,r=.16):
 # Six-sided, sharpened timber top; bottom anchored slightly below grade.
 n=6
 points=[(x+r*math.cos(i*math.tau/n),z+r*math.sin(i*math.tau/n)) for i in range(n)]
 for i in range(n):
  a,b=points[i],points[(i+1)%n];t=.8+.14*(i%3)/2
  p.face('timber',[(a[0],-.25,a[1]),(b[0],-.25,b[1]),(b[0],h-.33,b[1]),(a[0],h-.33,a[1])],tint=(t,t*.97,t*.86))
  p.face('timber',[(a[0],h-.33,a[1]),(b[0],h-.33,b[1]),(x,h,z)],tint=(.91,.86,.73))
def wall_span(p,a,b,seed=11):
 rr=random.Random(seed);length=b-a;n=round(length/.29)
 for i in range(n):
  x=a+(i+.5)*length/n;stake(p,x,rr.uniform(-.025,.025),2.75+rr.uniform(-.15,.18),length/n*.56)
 for y in [.64,1.82]:p.beam((a,y,-.17),(b,y,-.17),.17,.19)
 for x in [a+.23,b-.23]:p.beam((x,-.15,-.03),(x,2.48,-.03),.25,.27)
 p.beam((a+.15,.45,-.27),(b-.15,1.81,-.27),.14,.14)
def palisade(p,kind,span):
 if kind=='corner':
  wall_span(p,0,2);q=Part();wall_span(q,0,2,29);p.add(q,(0,0,0),math.pi/2)
  stake(p,0,0,3.05,.21)
  return dict(width=2,depth=2,floorHeight=0,floorZones=[zone(1,0,2,.55,0),zone(0,-1,.55,2,0)],height=3.05,colliders=[collider(1,0,2,.56),collider(0,-1,.56,2)],connections=[dict(x=2,z=0,yaw=math.pi/2),dict(x=0,z=-2,yaw=math.pi)])
 wall_span(p,-span/2,span/2)
 if kind=='end':
  stake(p,span/2-.12,0,3.05,.20);p.beam((span/2-.2,1.86,0),(span/2-.2,0,-.83),.19,.19)
 return dict(width=span,depth=.60,floorHeight=0,height=3.05,colliders=[collider(0,0,span,.55)],connections=[dict(x=-span/2,z=0,yaw=-math.pi/2)]+([dict(x=span/2,z=0,yaw=math.pi/2)] if kind=='wall' else []))

def depot(p,r,food):
 fy=.45 if food else .20;b=shell(p,r,fy);h=roof(p,r,b);w,d=b['w'],b['d'];coll=b['colliders'];zones=[zone(0,0,w,d,fy)]
 if food:
  # Solid foundation under higher deck, clear front step and side shelves.
  p.box('masonry',(0,.095,0),(w-.08,.56,d-.08),(.88,.86,.77))
  for i in range(3):
   z=d/2+.23+i*.30;y=fy*(1-(i+1)/4);p.box('masonry',(0,y/2,z),(1.55,y,.40));zones.append(zone(0,z,1.55,.4,y))
  for x in [-2.03,2.03]:
   for z in [-1.8,.05,1.75]:
    p.box('planks',(x,fy+.53,z),(1.08,.13,1.45))
    for dz in [-.46,0,.46]:sack(p,x,fy+.60,z+dz,.23,.36)
    for dz in [-.42,.42]:barrel(p,x,fy,z+dz,.26,.51)
   coll.append(collider(x,0,1.2,5.1))
  anchors=[anchor('grain-storage',-2,0),anchor('food-shelves',2,0)]
 else:
  # Real stacks of long logs and planks, central loading lane.
  zones.append(ramp(p,5.55,d/2,d/2+1.6,fy,.04,'planks'))
  for x in [-3.64,3.64]:
   for z in [-1.9,.3,2.0]:
    p.box('timber',(x,fy+.1,z),(2.05,.20,.66))
    for j in range(3):
     for i in range(4):p.beam((x-.96,fy+.26+j*.23,z-.40+i*.26),(x+.96,fy+.26+j*.23,z-.40+i*.26),.22,.23,tint=(.81+.05*i,.76+.05*i,.66+.05*i))
   coll.append(collider(x,0,2.1,5.25))
  for x in [-1.6,0,1.6]:
   crate(p,x,fy,-2.26,1.02,.71,.85);coll.append(collider(x,-2.26,1.02,.85))
  anchors=[anchor('lumber-racks',-3.64,0),anchor('material-bins',0,-2.26)]
 return dict(width=w,depth=d,height=h,floorHeight=fy,floorZones=zones,colliders=coll,stations=anchors)

def tower(p):
 coll=[];deck=4.55
 for x in [-1.42,1.42]:
  for z in [-1.42,1.42]:
   p.box('masonry',(x,.18,z),(.64,.52,.64))
   p.beam((x,.35,z),(x,deck,z),.32,.32);coll.append(collider(x,z,.64,.64))
 for x in [-1.42,1.42]:
  p.beam((x,.55,-1.42),(x,deck-.20,1.42),.21,.22);p.beam((x,.55,1.42),(x,deck-.20,-1.42),.21,.22);coll.append(collider(x,0,.30,2.84))
 p.beam((-1.42,.55,-1.42),(1.42,deck-.20,-1.42),.21,.22);p.beam((1.42,.55,-1.42),(-1.42,deck-.20,-1.42),.21,.22);coll.append(collider(0,-1.42,2.84,.30))
 p.add(floor(3.65,3.65),(0,deck,0))
 for x in [-1.68,1.68]:
  for z in [-1.68,1.68]:p.beam((x,deck,z),(x,deck+2.12,z),.21,.21)
  p.beam((x,deck+.92,-1.68),(x,deck+.92,1.68),.16,.16)
  for z in [-1.12,0,1.12]:p.beam((x,deck,z),(x,deck+.92,z),.10,.11)
 for z in [-1.68,1.68]:p.beam((-1.68,deck+.92,z),(1.68,deck+.92,z),.16,.16)
 # sloped visual ladder, kept to the rear side to avoid blocking the test.
 for x in [-.38,.38]:p.beam((x,0,-2.90),(x,deck,-1.53),.12,.12)
 for j in range(14):
  t=(j+1)/15;p.beam((-.38,deck*t,-2.9+1.37*t),(.38,deck*t,-2.9+1.37*t),.09,.12)
 coll.append(collider(0,-2.2,.9,1.5))
 for s in [-1,1]:p.add(roof_half('shingle',2.05,1.36,4.0,-s),(s*2.05,deck+2.10,0))
 p.beam((0,deck+3.5,-2.05),(0,deck+3.5,2.05),.16,.17)
 return dict(width=4.1,depth=5.1,height=deck+3.5,floorHeight=0,colliders=coll,stations=[dict(kind='lookout',x=0,z=0,y=deck,visualOnly=True)])

def gatehouse(p):
 w,d=8,4;coll=[]
 # Side masonry volumes and a real three-metre open passage.
 for x in [-2.78,2.78]:
  p.box('masonry',(x,1.45,0),(2.44,3.2,4.0),(.88,.87,.80));coll.append(collider(x,0,2.44,4))
  for z in [-2.05,2.05]:
   p.beam((x-1.04,0,z),(x-1.04,3.2,z),.22,.22);p.beam((x+1.04,0,z),(x+1.04,3.2,z),.22,.22)
 for x in [-1.48,1.48]:
  # Open braced leaves stand along the sides; not a collision wall across entry.
  p.box('planks',(x,1.36,.52),(.16,2.72,1.42),(.76,.74,.64))
  for y in [.35,1.38,2.42]:p.box('timber',(x,y,.52),(.24,.18,1.42))
  p.beam((x,.3,1.15),(x,2.4,-.12),.15,.16)
  coll.append(collider(x,.52,.24,1.42))
 # Full upper guard chamber built with existing wall modules.
 upper=dict(widthBays=4,depthBays=2,wallHeight=2.25,fill='planks',roof='shingle',roofAxis='x',rise=1.8,walls=dict(front=['window','window','window','window'],back=['window','solid','solid','window'],left=['window','solid'],right=['solid','window']))
 b=shell(p,upper,3.30,ground=False);h=roof(p,upper,b)
 for z in [-2.17,2.17]:
  p.beam((-4.22,3.21,z),(4.22,3.21,z),.30,.29)
  for x in [-3.8,-2.45,-1.12,1.12,2.45,3.8]:p.beam((x,2.76,z-sgn(z)*.12),(x,3.22,z+sgn(z)*.14),.17,.17)
 return dict(width=w,depth=d,height=h,floorHeight=0,colliders=coll,stations=[anchor('gate-passage',0,0),dict(kind='guard-room',x=0,z=0,y=3.3,visualOnly=True)],connections=[dict(x=-4,z=0,yaw=-math.pi/2),dict(x=4,z=0,yaw=math.pi/2)])
def sgn(z):return 1 if z>0 else -1

def build_infrastructure(key,r):
 p=Part();k=r['kind']
 if k in ('resource','food'):m=depot(p,r,k=='food')
 elif k in ('woodbridge','stonebridge'):m=bridge(p,r,k=='stonebridge')
 elif k in ('wall','corner','end'):m=palisade(p,k,r['span'])
 elif k=='tower':m=tower(p)
 elif k=='gatehouse':m=gatehouse(p)
 else:raise ValueError(k)
 return p,{**m,'infrastructure':True}
