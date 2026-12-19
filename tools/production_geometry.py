"""Production structures, visual workstation anchors and reusable prop geometry.
Original architectural art only; anchors are local metres, no gameplay definitions."""
import math,random
from pathlib import Path
import numpy as np
from PIL import Image
from architecture_geometry import Part, MATERIALS, floor, roof_half, bench, fireplace, chimney, gable, vec, unit
from residential_geometry import shell,roof,lean_veranda
from agriculture_geometry import collider,lean_shed,trough

EXTRA={'iron':.75,'ceramic':.8,'linen':1.1,'leather':.9}
def make_prop_textures(out):
 # Shared small repeatable pigments from existing source texture detail; not new
 # image-generation content. Preserve all six original architectural tiles.
 rng=np.random.default_rng(764);n=192;y,x=np.mgrid[:n,:n];noise=rng.normal(0,1,(n,n));mottle=np.sin(x*.07+np.sin(y*.13))+np.cos(y*.07+np.sin(x*.08))
 base=Image.open(out/'plaster.jpg').convert('L').resize((n,n),Image.Resampling.LANCZOS);pattern=np.asarray(base)/255
 for name,rgb in [('iron',(117,122,120)),('ceramic',(169,103,67)),('linen',(214,199,157)),('leather',(133,91,56))]:
  if name=='iron':f=.90+.10*mottle+.055*noise+.05*np.sin(x*.6+y*.2)
  elif name=='linen':f=.87+.09*np.sin(x*2.7)+.09*np.sin(y*2.7)+.03*noise
  else:f=.77+.24*pattern+.045*mottle+.025*noise
  a=np.clip(np.array(rgb)[None,None,:]*f[:,:,None],0,255).astype('uint8');Image.fromarray(a).save(out/f'{name}.jpg',quality=90,optimize=True)
 MATERIALS.update(EXTRA)

def lathe(p,mat,origin,rings,n=12,tint=(1,1,1),closed=True):
 x,y,z=origin
 def v(i,j):
  height,r=rings[i];a=math.tau*j/n
  return (x+r*math.cos(a),y+height,z+r*math.sin(a))
 for i in range(len(rings)-1):
  for j in range(n):
   p.face(mat,[v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)],[[j/n,rings[i][0]],[j/n,rings[i+1][0]],[(j+1)/n,rings[i+1][0]],[(j+1)/n,rings[i][0]]],tint)
 if closed:
  p.face(mat,[v(0,j) for j in reversed(range(n))],tint=tint);p.face(mat,[v(len(rings)-1,j) for j in range(n)],tint=tint)

def barrel(p,x,y,z,r=.36,h=.68):
 lathe(p,'planks',(x,y,z),[(0,r*.80),(.08,r*.94),(h*.48,r),(h-.08,r*.94),(h,r*.80)],12,(.84,.81,.70))
 for q in [.12,h-.15]:lathe(p,'iron',(x,y+q,z),[(0,r*.97),(.055,r*.97)],12,(.70,.72,.70),False)

def pot(p,x,y,z,r=.20,h=.32,tint=(1,1,1)):
 lathe(p,'ceramic',(x,y,z),[(0,r*.58),(.05*h,r*.7),(.42*h,r),(.78*h,r*.83),(.92*h,r*.62),(h,r*.70),(h,r*.59),(h*.87,r*.52),(h*.31,r*.67)],10,tint,False)

def log(p,a,b,r=.17):
 a=vec(*a);b=vec(*b);d=unit(b-a);u=unit(np.cross(d,vec(0,1,0) if abs(d[1])<.94 else vec(1,0,0)));v=unit(np.cross(d,u));n=8
 rings=[[pt+r*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)] for pt in [a,b]]
 for j in range(n):p.face('timber',[rings[0][j],rings[0][(j+1)%n],rings[1][(j+1)%n],rings[1][j]],tint=(.67,.66,.56))
 p.face('planks',rings[0][::-1],tint=(1,.89,.68));p.face('planks',rings[1],tint=(1,.89,.68))

def rack(p,x,z,w=2.1,h=1.65):
 for i in [-1,1]:p.beam((x+i*w*.48,0,z),(x+i*w*.48,h,z),.115,.115)
 for y in [.32,h-.16]:p.beam((x-w/2,y,z),(x+w/2,y,z),.12,.16)
def shelf(p,x,z,w=1.9,h=1.7):
 for q in [-1,1]:p.beam((x+q*w*.47,0,z),(x+q*w*.47,h,z),.11,.32)
 for y in [.30,.88,1.43]:p.box('planks',(x,y,z),(w,.10,.43))
def chest(p,x,z,w=1.0):
 p.box('planks',(x,.31,z),(w,.57,.56),(.80,.77,.64));p.box('timber',(x,.63,z),(w+.06,.10,.61))
 for xx in [x-w*.32,x+w*.32]:p.box('iron',(xx,.33,z+.285),(.09,.50,.026),(.54,.53,.48))
 p.box('iron',(x,.50,z+.30),(.13,.14,.05),(.8,.80,.76))
 return collider(x,z,w,.58)
def saw_horse(p,x,z):
 for u in [-.48,.48]:
  for v in [-1,1]:p.beam((x+u,0,z+v*.36),(x+u,.81,z+v*.07),.11,.11)
 p.beam((x-.62,.82,z),(x+.62,.82,z),.14,.12)
def cloth_roll(p,x,y,z,color):
 # Horizontal textile cylinder oriented X, simple 10-sided loops.
 q=Part();lathe(q,'linen',(0,0,0),[(0,.13),(.8,.13)],10,color)
 for mat,m in q.meshes.items():
  dst=p.meshes[mat];off=len(dst.p)
  for pos,n,uv,col in zip(m.p,m.n,m.uv,m.c):dst.vert(vec(pos[1]+x,pos[0]+y,pos[2]+z),vec(n[1],n[0],n[2]),uv,col)
  for i in range(0,len(m.i),3):dst.i.extend([off+m.i[i],off+m.i[i+2],off+m.i[i+1]])
def herbs(p,x,y,z,seed):
 rr=random.Random(seed)
 for j in range(6):
  a=j*math.tau/6;d=vec(math.cos(a),0,math.sin(a));b=vec(x,y,z);end=b+d*.13+vec(0,-rr.uniform(.25,.42),0)
  p.beam(b,end,.019,.019,mat='timber',tint=(.63,.69,.45))
  for f in [.48,.83]:
   q=b+(end-b)*f;u=vec(-d[2],0,d[0]);p.face('linen',[q,q+d*.12+vec(0,-.065,0),q+u*.045+vec(0,-.10,0)],tint=(.31,.49+.06*(j%2),.20),normal=d)
def anchor(type,x,z):return dict(kind=type,x=x,z=z)
def veranda(p,b,center,span,run,kind='shingle'):
 coll=lean_veranda(p,b,center,span,run,kind);zone=dict(x=center,z=b['z']+b['d']/2+run*.4,width=span-.1,depth=run+.10,height=.24);return coll,zone
def build_production(key,r):
 p=Part();k=r['kind'];fy=.20;coll=[];zones=[];stations=[];components=[];h=3.;w=6;d=4
 if k=='woodcutter':
  w=6.8;d=5.6;coll,h=lean_shed(p,6.8,3.2,-1.2,2.25,'planks','thatch')
  # Lower open work yard, log stack on one side, chopping stump opposite.
  for j in range(3):
   for i in range(4-j):
    x=-2.95+j*.17+i*.36;z=-1.40;log(p,(x,.18+j*.33,z-1.02),(x+.025,.18+j*.33,z+1.02),.17)
  coll.append(collider(-2.3,-1.40,1.75,2.2))
  lathe(p,'timber',(1.68,0,.48),[(0,.35),(.45,.32),(.51,.33)],11,(.78,.73,.58));p.box('planks',(1.68,.515,.48),(.48,.045,.46))
  for i in range(6):
   x=2.0+i*.18;log(p,(x,.13,-1.56),(x,.13,-.66),.11)
  p.beam((1.64,.56,.45),(2.0,1.13,.45),.057,.057);p.box('iron',(2.0,1.13,.45),(.29,.15,.09))
  coll.append(collider(1.68,.48,.68,.68));stations=[anchor('chopping-block',1.68,.48),anchor('log-rack',-2.3,-1.4)];components=['lean-shed','logs','chopping-block']
 elif k=='pottery':
  w=8.7;d=5.5;coll,h=lean_shed(p,5.0,3.5,-.65,2.24,'plaster','shingle')
  # Move shed geometry left, reserve east bay for kiln; all colliders follow.
  p=Part().add(p,(-1.65,0,0))
  for q in coll:q['x']-=1.65
  # Domed kiln with genuinely open firebox, clay dome and flue.
  x=2.70;z=-.85;rad=1.07;n=16
  for j in range(n):
   a=math.tau*j/n;b=math.tau*(j+1)/n
   def v(ang,y,rr):return (x+rr*math.cos(ang),y,z+rr*math.sin(ang))
   if j not in (3,4):p.face('masonry',[v(a,0,rad),v(a,.65,rad),v(b,.65,rad),v(b,0,rad)])
   rings=[(.65,rad),(.90,.98),(1.20,.76),(1.51,.39),(1.60,.19)]
   for i in range(len(rings)-1):
    y0,r0=rings[i];y1,r1=rings[i+1];p.face('ceramic',[v(a,y0,r0),v(a,y1,r1),v(b,y1,r1),v(b,y0,r0)],tint=(.91,.78,.64))
  lathe(p,'ceramic',(x,1.54,z),[(0,.24),(.52,.18),(.57,.23),(.64,.23),(.64,.16),(.52,.12)],12,(.82,.72,.61),False)
  coll.append(collider(x,z,2.14,2.14))
  # Wheel with thick clay disc and seat.
  lathe(p,'timber',(-1.3,0,.25),[(0,.32),(.1,.32),(.12,.115),(.56,.115),(.58,.39),(.69,.39)],12)
  pot(p,-1.3,.69,.25,.16,.29);coll.append(collider(-1.3,.25,.78,.78))
  shelf(p,-2.5,-1.96,2.14)
  for y in [.36,.94,1.49]:
   for i in range(4):pot(p,-3.25+i*.49,y,-1.96,.13+(i%2)*.025,.24+(i%3)*.045,(.90+.035*i,.85+.025*i,.73+.035*i))
  coll.append(collider(-2.5,-1.96,2.14,.43));stations=[anchor('pottery-wheel',-1.3,.25),anchor('kiln',x,z),anchor('drying-shelf',-2.5,-1.96)];components=['lean-shed','kiln','pottery-wheel','vessels']
 elif k=='dock':
  w=3.8;d=11.0;deck=.44;h=1.65
  # A narrow entrance pier with a wider landing, continuous deck at the same elevation.
  for zz,span,depth in [(-2.6,2.45,5.8),(2.9,3.8,5.2)]:
   p.box('planks',(0,deck-.08,zz),(span,.16,depth),(.90,.85,.74));zones.append(dict(x=0,z=zz,width=span,depth=depth,height=deck))
   for side in [-1,1]:
    for z in np.linspace(zz-depth/2+.24,zz+depth/2-.24,3):
     p.beam((side*(span/2-.13),-2.55,z),(side*(span/2-.13),deck+.67,z),.16,.16)
    p.beam((side*(span/2-.13),deck+.53,zz-depth/2+.24),(side*(span/2-.13),deck+.53,zz+depth/2-.24),.12,.11)
    coll.append(collider(side*(span/2-.13),zz,.16,depth-.40))
  # No rail across the shore connection or along the end used for fishing.
  for x in [-1.65,1.65]:p.beam((x,-2.55,5.25),(x,deck+.93,5.25),.21,.21)
  barrel(p,1.10,deck,3.68,.25,.55);coll.append(collider(1.10,3.68,.52,.52))
  stations=[anchor('mooring',0,4.8),anchor('fishing-platform',0,3.0)];components=['pier','landing','piles','rails']
  return p,dict(width=w,depth=d,floorHeight=deck,floorZones=zones,colliders=coll,components=components,height=h,stories=1,production=True,stations=stations)
 else:
  b=shell(p,r,fy);coll=b['colliders'];components=b['parts'];w,d=b['w'],b['d'];h=roof(p,r,b)
  zones=[dict(x=0,z=0,width=w,depth=d,height=fy)]
  if k=='smith':
   # Blackened open hearth and tall external chimney, iron anvil, water barrel.
   p.add(fireplace(),(-1.74,fy,-1.45));p.add(chimney(h+.65-(fy+1.86)),(-1.74,fy+1.86,-1.56))
   coll.append(collider(-1.74,-1.45,1.65,1.0));h+=.65
   lathe(p,'timber',(0,fy,.23),[(0,.31),(.73,.29)],10,(.68,.66,.55))
   p.box('iron',(0,fy+.78,.23),(.48,.16,.37),(.73,.74,.71));p.box('iron',(0,fy+.99,.23),(.72,.14,.29));p.face('iron',[(.34,fy+1.05,.11),(.77,fy+1.01,.23),(.34,fy+1.05,.35)],tint=(.86,.87,.84))
   barrel(p,1.95,fy,-1.18,.38,.70);coll.extend([collider(0,.23,.68,.68),collider(1.95,-1.18,.76,.76)])
   rack(p,1.14,-1.90,1.55,1.62)
   for j in range(4):
    x=.55+j*.38;p.beam((x,.59,-1.81),(x,1.48,-1.81),.055,.055);p.box('iron',(x,1.32,-1.8),(.23,.11,.07),(.86,.87,.85))
   stations=[anchor('forge',-1.74,-1.45),anchor('anvil',0,.23),anchor('quench-tub',1.95,-1.18)]
  elif k=='carpenter':
   for x in [-2.26,2.22]:
    p.add(bench(),(x,fy,-2.16));coll.append(collider(x,-2.16,1.87,.65))
   for z in [-.15,1.12]:saw_horse(p,.80,z);coll.append(collider(.80,z,1.25,.75))
   for i in range(7):
    p.box('planks',(-3.22,fy+.12+i*.12,.05),(1.12,.10,3.65),(.89+.015*(i%3),.85,.73))
   coll.append(collider(-3.22,.05,1.12,3.65));stations=[anchor('carpentry-bench',2.22,-2.16),anchor('sawhorses',.80,.48),anchor('plank-storage',-3.22,.05)]
  elif k=='hunter':
   c,q=veranda(p,b,0,3.7,1.55,'thatch');coll+=c;zones.append(q)
   p.add(bench(),(-1.91,fy,-1.37));coll.append(collider(-1.91,-1.37,1.87,.65));coll.append(chest(p,1.93,-1.45))
   rack(p,-2.07,2.57,1.30,1.98)
   # Stretched hide, irregular perimeter, lash strips.
   c=vec(-2.07,1.15,2.57);pts=[(-.39,.62),(-.22,.40),(-.52,.12),(-.36,-.15),(-.48,-.51),(0,-.37),(.47,-.51),(.32,-.12),(.49,.12),(.21,.35),(.38,.62),(0,.48)]
   for j in range(len(pts)):
    a=vec(pts[j][0],pts[j][1],0)+c;bb=vec(pts[(j+1)%len(pts)][0],pts[(j+1)%len(pts)][1],0)+c;p.face('leather',[c,a,bb],tint=(.90,.84,.73))
   stations=[anchor('dressing-bench',-1.91,-1.37),anchor('hide-rack',-2.07,2.57),anchor('storage-chest',1.93,-1.45)]
  elif k=='sewing':
   # Fabric awning rather than another thatch porch.
   for x in [-2.31,2.31]:p.beam((x,0,3.38),(x,2.02,3.38),.125,.125);coll.append(collider(x,3.38,.13,.13))
   p.beam((-2.40,2.04,3.38),(2.40,2.04,3.38),.13,.13)
   for i in range(8):
    x=-2.4+i*.60;shade=(.80,.46,.29) if i%2 else (.98,.97,.87)
    p.face('linen',[(x,2.44,2.01),(x+.60,2.44,2.01),(x+.60,2.04,3.45),(x,2.04,3.45)],tint=shade)
    p.face('linen',[(x,2.04,3.45),(x+.60,2.04,3.45),(x+.60,1.89,3.45),(x,1.89,3.45)],tint=shade)
   p.add(bench(),(1.69,fy,-1.24));coll.append(collider(1.69,-1.24,1.87,.65))
   for i in range(3):cloth_roll(p,1.02,fy+1.02+i*.025,-1.44+i*.23,[(.85,.42,.32),(.72,.80,.63),(.96,.94,.83)][i])
   # Upright loom, warp threads and seated bench.
   x=-1.78;z=-.98
   for u in [-.65,.65]:p.beam((x+u,fy,z),(x+u,fy+1.78,z),.13,.16)
   for y in [.42,1.72]:p.beam((x-.66,fy+y,z),(x+.66,fy+y,z),.12,.13)
   for i in range(20):p.beam((x-.54+i*.057,fy+.48,z),(x-.54+i*.057,fy+1.66,z),.011,.011,mat='linen')
   p.face('linen',[(x-.54,fy+.52,z+.018),(x+.54,fy+.52,z+.018),(x+.54,fy+1.06,z+.018),(x-.54,fy+1.06,z+.018)],tint=(.65,.45,.33))
   p.box('planks',(x,fy+.48,z+.52),(1.12,.12,.37));coll.append(collider(x,z,1.36,.5))
   stations=[anchor('loom',x,z),anchor('cutting-table',1.69,-1.24)]
  elif k=='herbalist':
   # Airy pergola with hand-tied bunches of herbs; compact steep silhouette.
   for x in [-1.81,1.81]:p.beam((x,0,3.24),(x,2.08,3.24),.13,.13);p.beam((x,2.08,3.24),(x,2.35,2.0),.12,.12);coll.append(collider(x,3.24,.16,.16))
   for y,z in [(2.08,3.24),(2.34,2.0)]:p.beam((-1.88,y,z),(1.88,y,z),.12,.13)
   for i in range(7):
    x=-1.72+i*.57;p.beam((x,2.08,3.24),(x,2.34,2.0),.08,.08)
    herbs(p,x,2.08,3.24,682+i)
   p.add(bench(),(.86,fy,-1.26));coll.append(collider(.86,-1.26,1.87,.65))
   shelf(p,-1.64,-1.63,.87)
   for y in [.36,.94,1.49]:
    for i in range(2):pot(p,-1.88+i*.43,fy+y,-1.63,.11,.23,(.82,.84,.72))
   coll.append(collider(-1.64,-1.63,.87,.43));stations=[anchor('herb-preparation',.86,-1.26),anchor('drying-herbs',0,3.24)]
  elif k=='fishing':
   c,q=veranda(p,b,0,4.4,1.48,'shingle');coll+=c;zones.append(q)
   p.add(bench(),(1.66,fy,-1.30));coll.append(collider(1.66,-1.30,1.87,.65));barrel(p,-2.06,fy,-1.30,.29,.58);coll.append(collider(-2.06,-1.30,.58,.58))
   rack(p,1.46,2.62,1.42,2.0)
   for j in range(4):
    x=.99+j*.31;y=1.46;z=2.62
    p.face('iron',[(x,y+.20,z),(x+.09,y+.045,z+.01),(x,y-.12,z),(x-.09,y+.045,z-.01)],tint=(.88,.97,.98))
    p.face('iron',[(x,y-.10,z),(x-.073,y-.22,z),(x+.073,y-.22,z)],tint=(.75,.87,.89))
   p.beam((-1.55,fy+.05,1.1),(-2.42,fy+2.18,1.4),.042,.042)
   stations=[anchor('fish-cleaning-bench',1.66,-1.30),anchor('fish-drying-rack',1.46,2.62),anchor('basket-storage',-2.06,-1.30)]
  components+=['workstation-props']
 if not zones:zones=[dict(x=0,z=0,width=w,depth=d,height=0)]
 return p,dict(width=w,depth=d,floorHeight=fy if k not in ('woodcutter','pottery') else 0,floorZones=zones,colliders=coll,components=components,height=h,stories=1,production=True,stations=stations)
