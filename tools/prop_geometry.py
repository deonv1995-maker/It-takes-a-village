"""Original standalone interiors in metre-scale Y-up coordinates.
No inventory, equipment, job, placement or light simulation lives here."""
import math,random
from architecture_geometry import Part,MATERIALS
from production_geometry import EXTRA,lathe,log,chest,shelf
from agriculture_geometry import collider
MATERIALS.update(EXTRA)

def softbox(p,mat,x,y,z,w,h,d,tint,bevel=.06):
 # Rounded rectangle cross-section: bevelled bedding and rounded seat edges.
 b=min(bevel,w*.22,d*.22,h*.43)
 pts=[(-w/2+b,-d/2),(w/2-b,-d/2),(w/2,-d/2+b),(w/2,d/2-b),(w/2-b,d/2),(-w/2+b,d/2),(-w/2,d/2-b),(-w/2,-d/2+b)]
 rings=[]
 for yy,s in [(y,.88),(y+b,1),(y+h-b,1),(y+h,.88)]:
  rings.append([(x+u*s,yy,z+v*s) for u,v in pts])
 p.face(mat,rings[0],tint=tint);p.face(mat,rings[-1][::-1],tint=tint)
 for a,c in zip(rings,rings[1:]):
  for i in range(8):
   j=(i+1)%8;p.face(mat,[a[i],a[j],c[j],c[i]],tint=tint)

def bed(p,w,d,double):
 for x in [-w/2+.09,w/2-.09]:
  for z in [-d/2+.09,d/2-.09]:
   p.beam((x,0,z),(x,(1.10 if double else .97) if z<0 else .61,z),.15,.15)
  p.beam((x,.30,-d/2+.05),(x,.30,d/2-.05),.16,.22)
 for z in [-d/2+.08,d/2-.08]:
  p.beam((-w/2+.04,.33,z),(w/2-.04,.33,z),.20,.15)
  if z<0:
   p.box('planks',(0,.71,z),(w-.16,.36,.07),(.89,.85,.76));p.beam((-w/2,.93,z),(w/2,.93,z),.13,.14)
   if double:
    p.box('planks',(0,1.0,z),(w-.22,.14,.10),(.92,.88,.76))
 for z in [-.65,-.22,.22,.65]:
  p.beam((-w/2+.07,.38,z),(w/2-.07,.38,z),.12,.09,mat='planks')
 softbox(p,'linen',0,.40,0,w-.16,.17,d-.17,(.90,.86,.72))
 tone=(.72,.39,.24) if double else (.34,.53,.64)
 softbox(p,'linen',0,.56,d*.095,w-.13,.12,d*.72,tone,.045)
 for x in [-w/2+.07,w/2-.07]:
  p.box('linen',(x,.525,d*.095),(.045,.20,d*.70),tone)
 for z in [.34,.48,.62]:
  p.box('linen',(0,.682,z),(w-.19,.014,.035),(.90,.77,.49))
 for x in ([-w*.23,w*.23] if double else [0]):
  softbox(p,'linen',x,.56,-d*.34,w*.36 if double else w*.69,.20,.44,(.99,.96,.84),.075)

def table(p,w,d,h):
 for i in range(5):
  z=-d/2+(i+.5)*d/5;p.box('planks',(0,h-.045,z),(w-.018*(i%2),.09,d/5-.005),(.88+.025*(i%3),.85,.72))
 for x in [-w*.34,w*.34]:
  for s in [-1,1]:
   p.beam((x+s*.04,0,s*d*.40),(x,h-.10,s*d*.23),.13,.14)
  p.beam((x,.27,-d*.36),(x,.27,d*.36),.115,.12)
 p.beam((-w*.43,.27,0),(w*.43,.27,0),.15,.13)
def chair(p,w,d):
 softbox(p,'planks',0,.42,0,w,.065,d,(.92,.86,.72),.045)
 for x in [-w*.36,w*.36]:
  for z in [-d*.36,d*.36]:p.beam((x*1.17,0,z*1.17),(x,.45,z),.09,.09)
  p.beam((x,.45,-d*.36),(x,.99,-d*.43),.085,.085)
 for y in [.57,.75,.94]:
  p.beam((-w*.36,y,-d*.39),(w*.36,y,-d*.39),.10,.08,mat='planks')
 for z in [-d*.38,d*.38]:p.beam((-w*.40,.20,z),(w*.40,.20,z),.06,.07)
def bench(p,w,d):
 softbox(p,'planks',0,.40,0,w,.08,d,(.92,.87,.76),.035)
 for x in [-w*.35,w*.35]:
  for s in [-1,1]:p.beam((x,0,s*d*.45),(x,.42,s*d*.24),.12,.11)
  p.beam((x,.18,-d*.34),(x,.18,d*.34),.09,.10)
 p.beam((-w*.43,.18,0),(w*.43,.18,0),.12,.09)
def cupboard(p,w,d,h):
 p.box('planks',(0,h/2+.02,0),(w-.07,h-.20,d-.05),(.77,.73,.62))
 for x in [-w*.36,w*.36]:
  for z in [-d*.33,d*.33]:p.beam((x,0,z),(x,.16,z),.12,.12)
 p.box('timber',(0,h-.07,0),(w,.14,d),(.91,.85,.71));p.box('timber',(0,.17,0),(w,.10,d-.015))
 for x in [-w*.245,w*.245]:
  p.box('planks',(x,h*.51,d/2-.009),(w*.45,h*.76,.035),(.90,.85,.71))
  for side in [-1,1]:p.beam((x+side*w*.205,.29,d/2+.025),(x+side*w*.205,h-.18,d/2+.025),.065,.054)
  for y in [.31,h*.53,h-.18]:p.box('timber',(x,y,d/2+.025),(w*.43,.065,.055))
  for y in [.47,h-.34]:p.box('iron',(x+(-1 if x<0 else 1)*w*.19,y,d/2+.057),(.113,.07,.025),(.65,.65,.59))
 for x in [-.065,.065]:p.box('iron',(x,h*.52,d/2+.052),(.048,.12,.045),(.76,.73,.59))
def ironpot(p,x=0,y=0,z=0,r=.19,handle=True):
 lathe(p,'iron',(x,y,z),[(0,r*.48),(.04,r*.73),(.10,r),(.19,r*.92),(.22,r*.81),(.23,r*.88),(.23,r*.72),(.20,r*.68),(.07,r*.49)],14,(.57,.57,.53),False)
 lathe(p,'iron',(x,y+.059,z),[(0,r*.49),(.012,r*.50)],14,(.57,.57,.53))
 for i in range(3):
  a=math.tau*i/3;p.beam((x+r*.61*math.cos(a),y,z+r*.61*math.sin(a)),(x+r*.71*math.cos(a),y+.065,z+r*.71*math.sin(a)),.032,.035,mat='iron')
 if handle:
  for i in range(10):
   a=math.pi*i/10;b=math.pi*(i+1)/10
   p.beam((x+r*.91*math.cos(a),y+.18+r*.73*math.sin(a),z),(x+r*.91*math.cos(b),y+.18+r*.73*math.sin(b),z),.014,.014,mat='iron')
def tripod(p):
 for i in range(3):
  a=math.tau*i/3;p.beam((.63*math.cos(a),0,.63*math.sin(a)),(.04*math.cos(a),1.53,.04*math.sin(a)),.055,.055,mat='iron',tint=(.75,.76,.73))
 lathe(p,'iron',(0,1.49,0),[(0,.085),(.055,.085)],10,(.65,.67,.64),False)
 p.beam((0,1.5,0),(0,.69,0),.023,.023,mat='iron')
 ironpot(p,0,.40,0,.25,True)
def lantern(p):
 lathe(p,'iron',(0,0,0),[(0,.085),(.035,.099),(.060,.087)],6,(.62,.65,.61))
 for i in range(6):
  a=math.tau*i/6;b=math.tau*(i+1)/6
  x,z=.088*math.cos(a),.088*math.sin(a);u,v=.088*math.cos(b),.088*math.sin(b)
  p.face('linen',[(x,.055,z),(u,.055,v),(u,.245,v),(x,.245,z)],tint=(.98,.72,.29))
  p.beam((x,.055,z),(x,.255,z),.016,.016,mat='iron')
 lathe(p,'iron',(0,.245,0),[(0,.096),(.027,.10),(.068,.042),(.077,.025)],6,(.72,.74,.69))
 for i in range(8):
  a=math.pi*i/8;b=math.pi*(i+1)/8;p.beam((.045*math.cos(a),.312+.049*math.sin(a),0),(.045*math.cos(b),.312+.049*math.sin(b),0),.012,.012,mat='iron')
def candle(p):
 lathe(p,'iron',(0,0,0),[(0,.042),(.012,.070),(.022,.070),(.026,.037)],12,(.69,.68,.55))
 lathe(p,'linen',(0,.025,0),[(0,.031),(.02,.034),(.17,.028),(.192,.024)],12,(1,.98,.85))
 for x,z,l in [(.028,0,.065),(-.018,.020,.10),(.004,-.027,.045)]:
  p.beam((x,.215-l,z),(x,.208,z),.009,.009,mat='linen',tint=(1,.98,.86))
 p.beam((0,.216,0),(0,.23,0),.007,.007,mat='iron',tint=(.12,.12,.09))
 lathe(p,'linen',(0,.226,0),[(0,.009),(.012,.015),(.034,.002)],8,(1,.67,.23))
def rug(p,w,d):
 colors=[(.49,.56,.37),(.82,.66,.40),(.62,.42,.26),(.89,.81,.60)]
 n=17
 for i in range(n):
  z=-d/2+.045+(i+.5)*(d-.09)/n;p.box('linen',(0,.008,z),(w,.016,(d-.09)/n+.002),colors[(i if i<=8 else 16-i)%4])
 for x in [-w/2+.02,w/2-.02]:p.box('linen',(x,.017,0),(.034,.008,d-.08),(.55,.42,.25))
 for z in [-d/2,d/2]:
  for i in range(27):
   x=-w/2+(i+.5)*w/27;p.face('linen',[(x-.009,.009,z*.90),(x+.009,.009,z*.90),(x+.009,.007,z),(x-.009,.007,z)],tint=(.78,.70,.53))
def firepit(p):
 rr=random.Random(129)
 for i in range(13):
  a=i*math.tau/13;r=.49+rr.uniform(-.035,.035)
  softbox(p,'masonry',r*math.cos(a),0,r*math.sin(a),rr.uniform(.19,.27),rr.uniform(.15,.24),rr.uniform(.19,.25),(.72+rr.random()*.22,.73,.65),.06)
 lathe(p,'masonry',(0,.012,0),[(0,.42),(.025,.42)],16,(.30,.29,.26))
 for a in [0,1.0,2.1]:
  log(p,(-.29*math.cos(a),.086,-.29*math.sin(a)),(.29*math.cos(a),.12,.29*math.sin(a)),.075)
def build_prop(key,r):
 p=Part();k=r['kind'];w,d,h=r['width'],r['depth'],r['height'];surfaces={}
 if k=='bed':bed(p,w,d,key=='double-bed')
 elif k=='table':table(p,w,d,h);surfaces['top']=h
 elif k=='chair':chair(p,w,d)
 elif k=='bench':bench(p,w,d)
 elif k=='chest':chest(p,0,0,w-.06);surfaces['top']=h
 elif k=='cupboard':cupboard(p,w,d,h)
 elif k=='shelf':shelf(p,0,0,w,h);surfaces.update(bottom=.35,middle=.93,top=1.48)
 elif k=='pot':ironpot(p)
 elif k=='tripod':tripod(p)
 elif k=='lantern':lantern(p)
 elif k=='candle':candle(p)
 elif k=='rug':rug(p,w,d)
 elif k=='firepit':firepit(p);surfaces['ground']=0
 else:raise ValueError(k)
 return p,{'width':w,'depth':d,'height':h,'floorHeight':0,'colliders':[collider(0,0,w,d)] if r['solid'] else [],'surfaces':surfaces,'category':r['category'],'description':r['description'],'label':r['label']}
