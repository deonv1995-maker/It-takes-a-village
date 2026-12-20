"""Original tools, workstation equipment and harvested items, metre-scale Y-up."""
import math,random
from architecture_geometry import Part,MATERIALS
from asset_geometry import vec,unit
from production_geometry import lathe,log
from prop_geometry import softbox
from outdoor_geometry import wheel
from agriculture_geometry import collider

WOOD=(.93,.83,.65)
METAL=(.71,.73,.70)
EDGE=(.97,.98,.96)
ROPE=(.75,.60,.37)
STONE=(.73,.76,.70)
MATERIALS['organic']=.40
BENCH_TOP_WIDTH,BENCH_TOP_DEPTH,BENCH_TOP_HEIGHT=2.65,1.20,.96

def shaft(p,points,radii,mat='timber',tint=WOOD,n=8):
    """Connected tapered rings, not overlapping cylinders."""
    pts=[vec(*a) for a in points];rings=[]
    for i,(a,r) in enumerate(zip(pts,radii)):
        d=unit(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])
        ref=vec(0,1,0) if abs(d[1])<.90 else vec(0,0,1)
        u=unit(ref-d*float(ref.dot(d)));v=unit(__import__('numpy').cross(d,u))
        rings.append([a+r*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)])
    for i in range(len(rings)-1):
        for j in range(n):
            k=(j+1)%n;p.face(mat,[rings[i][j],rings[i+1][j],rings[i+1][k],rings[i][k]],[(j/n,i*.2),(j/n,(i+1)*.2),((j+1)/n,(i+1)*.2),((j+1)/n,i*.2)],tint)
    p.face(mat,rings[0][::-1],tint=tint);p.face(mat,rings[-1],tint=tint)

def handle(p,length,r=.024,curve=.018):
    start=-length*.5;end=length*.5
    pts=[(start,0,0),(start+length*.14,0,-curve),(start+length*.45,0,-curve*.45),(start+length*.77,0,curve*.3),(end,0,0)]
    shaft(p,pts,[r*1.20,r,r*.87,r*.88,r*1.08])
    return start,end

def wraps(p,x,y,z,r,length,mat='leather',count=5):
    for i in range(count):
        a=x-length*.5+(i+.5)*length/count
        shaft(p,[(a-length/count*.38,y,z),(a+length/count*.38,y,z)],[r,r],mat,ROPE if mat=='leather' else METAL,n=8)

def blade(p,outline,thickness=.038,mat='iron',tint=METAL,edge_tint=EDGE):
    """Convex blade outline lies in XZ, beveled perimeter and real thickness."""
    cx=sum(x for x,z in outline)/len(outline);cz=sum(z for x,z in outline)/len(outline)
    edge=[(x,0,z) for x,z in outline]
    inner=[[(cx+(x-cx)*.83,s*thickness*.5,cz+(z-cz)*.83) for x,z in outline] for s in [-1,1]]
    for ring in inner:
        p.face(mat,ring,tint=tint)
        for i,a in enumerate(ring):
            j=(i+1)%len(ring);p.face(mat,[a,ring[j],edge[j],edge[i]],tint=edge_tint)

def wedge_axe(stone=False):
    p=Part();a,b=handle(p,.57 if stone else .79,.024 if stone else .025,.022)
    x=b-.025
    blade(p,[(x-.07,-.035),(x+.065,-.032),(x+.13,.105),(x+.115,.174),(x-.16,.192),(x-.11,.08)],.078 if stone else .063,'masonry' if stone else 'iron',(.67,.69,.62) if stone else METAL,(.92,.93,.86) if stone else EDGE)
    if stone:wraps(p,x-.042,0,0,.047,.12,'leather',6)
    else:shaft(p,[(x-.055,0,0),(x+.048,0,0)],[.037,.035],'iron',METAL)
    return p,(a+.145,0,-.014),(x-.03,0,.184),[1,0,0]

def hammer():
    p=Part();a,b=handle(p,.41,.019,.011)
    x=b-.025
    p.box('iron',(x,0,0),(.085,.074,.20),METAL)
    for z in [-.105,.105]:p.box('iron',(x,0,z),(.10,.092,.038),(.83,.84,.79))
    wraps(p,x-.027,0,0,.028,.05,'iron',2)
    return p,(a+.095,0,-.008),(x,0,.124),[1,0,0]

def pick():
    p=Part();a,b=handle(p,.88,.026,.01);x=b-.025
    # One continuous forged head, tapered to hooked points on either side.
    pts=[(x-.175,0,-.34),(x-.10,0,-.235),(x-.021,0,-.105),(x,0,0),(x-.013,0,.105),(x-.085,0,.235),(x-.15,0,.34)]
    shaft(p,pts,[.006,.023,.039,.046,.039,.023,.006],'iron',METAL,8)
    shaft(p,[(x-.065,0,0),(x+.038,0,0)],[.040,.035],'iron',METAL)
    return p,(a+.19,0,-.006),(x-.175,0,-.34),[1,0,0]

def shovel():
    p=Part();a,b=handle(p,.83,.022,.01);x=b-.03
    blade(p,[(x-.04,-.105),(x+.13,-.13),(x+.26,-.08),(x+.30,0),(x+.26,.08),(x+.13,.13),(x-.04,.105)],.045)
    shaft(p,[(x-.095,0,0),(x+.07,0,0)],[.030,.038],'iron',METAL)
    p.beam((a,.0,-.10),(a+.012,0,.10),.043,.036)
    return p,(a+.13,0,0),(x+.30,0,0),[1,0,0]

def hoe():
    p=Part();a,b=handle(p,1.04,.022,.01);x=b-.04
    # The eye/socket turns into a transverse plate. The cutting edge runs
    # across the handle axis, so this reads as a draw hoe instead of an axe.
    shaft(p,[(x-.065,0,0),(x+.03,0,0)],[.034,.034],'iron',METAL)
    shaft(p,[(x+.008,0,0),(x+.017,0,.063),(x+.008,0,.11)],[.025,.023,.021],'iron',METAL)
    head=Part()
    blade(head,[(-.04,.085),(.04,.085),(.108,.154),(.114,.211),(-.114,.211),(-.108,.154)],.026)
    # Rotate the local plate through 90 degrees about Z, preserving the handle.
    for name,mesh in head.meshes.items():
        target=p.meshes[name];offset=len(target.p)
        for pos,n,uv,color in zip(mesh.p,mesh.n,mesh.uv,mesh.c):
            target.vert(vec(x-pos[1],pos[0],pos[2]),vec(-n[1],n[0],n[2]),uv,color)
        target.i.extend(i+offset for i in mesh.i)
    return p,(a+.18,0,0),(x,0,.211),[1,0,0]

def curved_blade(p,outer,inner,th=.025):
    """A curved strip; thickness tapers toward the tip and inner cutting edge."""
    n=len(outer)
    for i in range(n-1):
        a,b=outer[i],outer[i+1];c,d=inner[i+1],inner[i]
        for side in [-1,1]:
            def v(pt,fac):return(pt[0],side*th*fac,pt[1])
            p.face('iron',[v(a,.5),v(b,.5),v(c,.06),v(d,.06)],tint=METAL)
        p.face('iron',[(a[0],-th*.5,a[1]),(b[0],-th*.5,b[1]),(b[0],th*.5,b[1]),(a[0],th*.5,a[1])],tint=(.54,.56,.54))
        # Bright narrow edge band
        p.face('iron',[(d[0],0,d[1]),(c[0],0,c[1]),(c[0],th*.055,c[1]),(d[0],th*.055,d[1])],tint=EDGE)

def sickle():
    p=Part();a,b=handle(p,.23,.022,.006)
    outer=[];inner=[]
    for i in range(14):
        q=-math.pi*.50+i*math.pi*1.16/13
        outer.append((.105+.225*math.cos(q),.205+.225*math.sin(q)))
        r=.225-(.061*(1-i/13)+.005)
        inner.append((.105+r*math.cos(q),.205+r*math.sin(q)))
    curved_blade(p,outer,inner,.038)
    shaft(p,[(b-.03,0,0),(b+.025,0,-.005)],[.027,.03],'iron',METAL)
    return p,(a+.058,0,0),outer[-1][0:1]+(0,outer[-1][1]),[1,0,0]

def scythe():
    p=Part();a,b=handle(p,1.53,.021,.063);x=b-.022
    outer=[];inner=[]
    for i in range(17):
        f=i/16;xx=x-.58*f+.09*math.sin(f*math.pi);zz=.54*f+.115*math.sin(f*math.pi)
        outer.append((xx,zz));inner.append((xx-.10*(1-f),zz-.04*(1-f)))
    curved_blade(p,outer,inner,.046)
    for xx,zz,s in [(a+.43,-.065,-1),(a+.81,.02,1)]:
        p.beam((xx,0,zz),(xx-.02,0,zz+s*.16),.039,.035)
    shaft(p,[(x-.08,0,0),(x+.03,0,0)],[.033,.035],'iron',METAL)
    return p,(a+.43,0,-.17),(outer[-1][0],0,outer[-1][1]),[1,0,0]

def rod():
    p=Part();a=-.91;b=.91
    pts=[(a,0,0),(-.55,0,.006),(0,0,-.007),(.60,0,.027),(b,0,.10)]
    shaft(p,pts,[.018,.015,.009,.005,.0035],'timber',(.90,.77,.48))
    wraps(p,a+.17,0,0,.022,.26,'leather',8)
    for x,r in [(-.30,.024),(.22,.015),(.60,.012)]:
        # low-poly bindings for line guide
        wraps(p,x,0,0,r,.021,'iron',2)
    path=[(b,0,.10),(.73,0,.15),(.45,0,.16),(.04,0,.15),(-.40,0,.14),(-.69,0,.10)]
    shaft(p,path,[.0028]*len(path),'linen',(.85,.78,.57),4)
    shaft(p,[(-.67,0,.10),(-.61,0,.10),(-.55,0,.10)],[.008,.024,.008],'timber',(.91,.38,.22))
    return p,(a+.15,0,0),(b,0,.10),[1,0,0]

def handsaw():
    p=Part();blade(p,[(-.15,-.095),(.43,-.036),(.48,.038),(-.15,.11)],.018,'iron',METAL)
    for i in range(17):
        x=-.12+i*.033;z=.103-i*.0042
        p.face('iron',[(x,0,z),(x+.022,0,z+.024),(x+.032,0,z-.003)],tint=EDGE)
    # Open wooden D handle.
    pts=[(-.13,0,-.10),(-.27,0,-.115),(-.36,0,-.065),(-.36,0,.075),(-.28,0,.115),(-.13,0,.10)]
    shaft(p,pts,[.031,.035,.035,.035,.035,.030])
    p.box('timber',(-.15,0,0),(.065,.055,.22),WOOD)
    for z in [-.067,.067]:p.box('iron',(-.14,.033,z),(.024,.009,.024),METAL)
    return p,(-.36,0,0),(.43,0,.043),[1,0,0]

def knife():
    p=Part();shaft(p,[(-.18,0,0),(-.13,0,.006),(-.06,0,0)],[.017,.022,.018])
    blade(p,[(-.055,-.027),(.16,-.025),(.22,-.006),(.14,.033),(-.055,.034)],.022)
    p.box('iron',(-.064,0,0),(.026,.045,.060),METAL)
    return p,(-.13,0,0),(.22,0,-.006),[1,0,0]

def torch():
    p=Part();a,b=handle(p,.61,.025,.009)
    shaft(p,[(b-.16,0,0),(b-.09,0,0),(b+.035,0,0)],[.034,.062,.073],'linen',(.77,.67,.48))
    wraps(p,b-.07,0,0,.067,.09,count=4)
    return p,(a+.14,0,-.008),(b+.035,0,0),[1,0,0]

def net():
    p=Part();l=.68;w=.40
    for i in range(12):
        z=-w+(i+.5)*w*2/12
        shaft(p,[(-l,0,z),(0,.02+.025*math.cos(z*7),z),(l,0,z)],[.006]*3,'linen',(.76,.68,.45),4)
    for i in range(17):
        x=-l+(i+.5)*l*2/17
        shaft(p,[(x,0,-w),(x,.032+.018*math.cos(x*4),0),(x,0,w)],[.006]*3,'linen',(.76,.68,.45),4)
    for z in [-w,w]:shaft(p,[(-l,0,z),(0,.04,z),(l,0,z)],[.014]*3,'leather',ROPE,6)
    for x in [-l,l]:shaft(p,[(x,0,-w),(x,.03,0),(x,0,w)],[.014]*3,'leather',ROPE,6)
    for x in [-.58,-.29,0,.29,.58]:
        shaft(p,[(x-.041,.02,-w),(x+.041,.02,-w)],[.023,.023],'timber',(.84,.55,.28),8)
    return p

def bench():
    p=Part()
    for x in [-1.16,1.16]:
        for z in [-.47,.47]:p.beam((x,0,z),(x,.87,z),.16,.16)
        p.beam((x,.28,-.53),(x,.28,.53),.13,.14)
    for z in [-.42,.42]:p.beam((-1.22,.35,z),(1.22,.35,z),.13,.15)
    for i in range(6):
        cell=BENCH_TOP_DEPTH/6;z=-BENCH_TOP_DEPTH/2+(i+.5)*cell;p.box('planks',(0,BENCH_TOP_HEIGHT-.06,z),(BENCH_TOP_WIDTH,.12,cell-.004),(.89+.025*(i%3),.80,.64))
    # Bench vice mounted below top, no overlap with the usable work surface.
    p.box('timber',(-1.19,.76,.63),(.23,.25,.12),WOOD)
    p.box('timber',(-.84,.76,.63),(.23,.25,.12),WOOD)
    shaft(p,[(-1.43,.72,.65),(-.72,.72,.65)],[.025,.025],'iron',METAL)
    p.beam((-1.40,.57,.65),(-1.40,.87,.65),.043,.043)
    return p,{'top':BENCH_TOP_HEIGHT}
def anvil():
    p=Part();log(p,(0,0,0),(0,.51,0),.29)
    p.box('iron',(0,.55,0),(.45,.09,.26),(.57,.59,.57))
    softbox(p,'iron',0,.58,0,.29,.19,.18,(.64,.66,.65),.03)
    p.box('iron',(-.065,.82,0),(.40,.14,.23),METAL)
    # forged horn tapers to a blunt point, oriented along X
    shaft(p,[(.12,.82,0),(.23,.82,0),(.43,.84,0)],[.105,.073,.012],'iron',METAL,10)
    p.box('iron',(-.245,.84,0),(.14,.065,.24),(.86,.87,.84))
    return p,{'top':.89}
def grindstone():
    p=Part()
    for x in [-.41,.41]:
        for z in [-.41,.41]:p.beam((x,0,z),(x*.8,.77,z*.43),.11,.13)
        p.beam((x,.23,-.36),(x,.23,.36),.10,.09)
    p.beam((-.53,.79,0),(.53,.79,0),.09,.09,mat='iron')
    shaft(p,[(-.11,.84,0),(.11,.84,0)],[.39,.39],'masonry',(.83,.81,.71),20)
    p.beam((.19,.84,0),(.55,.84,0),.07,.07,mat='iron')
    p.beam((.55,.84,0),(.55,1.03,.15),.07,.07,mat='iron')
    p.beam((.55,1.03,.15),(.72,1.03,.15),.065,.065)
    return p,{}
def spinning_wheel():
    p=Part()
    for x in [-.50,.50]:
        for z in [-.32,.32]:p.beam((x,0,z),(x,.47,z*.63),.09,.09)
    p.box('planks',(0,.48,0),(1.17,.10,.54),WOOD)
    # wheel plane is YZ; base spans X and Z.
    wheel(p,-.20,.98,0,.43,.065)
    for x in [-.33,-.07]:p.beam((x,.49,0),(x,.98,0),.06,.069)
    shaft(p,[(-.46,.98,0),(.08,.98,0)],[.035,.035],'iron',METAL)
    for z in [-.15,.15]:p.beam((.43,.49,z),(.43,.79,z),.055,.055)
    shaft(p,[(.41,.79,-.19),(.41,.79,.19)],[.030,.030],'timber',WOOD)
    p.box('planks',(.1,.12,.23),(.75,.06,.21),WOOD)
    p.beam((.45,.12,.23),(.10,.94,.15),.025,.025)
    return p,{}
def stick():
    p=Part();shaft(p,[(-.30,0,0),(-.13,.015,.027),(.07,.021,-.025),(.27,0,.02)],[.028,.023,.015,.010],'timber',(.72,.66,.48))
    shaft(p,[(-.06,.02,.002),(.06,.034,.09),(.11,.025,.13)],[.015,.010,.006],'timber',WOOD);return p
def rockshape(p,origin,radii,mat,tint,seed):
    rr=random.Random(seed);x,y,z=origin;rx,ry,rz=radii;n=9
    rings=[]
    for h,s in [(-1,.52),(-.40,.95),(.40,1),(.88,.48)]:
        rings.append([(x+rx*s*math.cos(i*math.tau/n)*rr.uniform(.87,1.10),y+ry*(h+rr.uniform(-.08,.08)),z+rz*s*math.sin(i*math.tau/n)*rr.uniform(.87,1.10)) for i in range(n)])
    for a,b in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n;shade=rr.uniform(.88,1.09);t=tuple(min(1,c*shade) for c in tint)
            p.face(mat,[a[i],a[j],b[j],b[i]],tint=t)
    p.face(mat,rings[0][::-1],tint=tint);p.face(mat,rings[-1],tint=tint)
def stone():
    p=Part();rockshape(p,(0,0,0),(.13,.09,.106),'masonry',STONE,3);return p
def ore():
    p=Part();rockshape(p,(0,0,0),(.16,.12,.13),'masonry',(.48,.46,.42),17)
    for x,y,z in [(-.07,.025,.113),(.095,.032,.095),(.035,.10,-.021),(-.08,.09,-.046)]:
        rockshape(p,(x,y,z),(.040,.026,.033),'iron',(.69,.46,.30),37+round((x+.2)*99))
    return p
def clay():
    p=Part()
    for i,(x,y,z,rx,ry,rz) in enumerate([(-.05,0,.015,.13,.08,.13),(.09,-.01,-.02,.11,.068,.10),(.03,.06,.008,.078,.07,.09)]):
        rockshape(p,(x,y,z),(rx,ry,rz),'ceramic',(.76,.47,.31),52+i)
    return p
def timber():
    p=Part();log(p,(-.50,.135,0),(.50,.135,.013),.135)
    shaft(p,[(.08,.22,.068),(.13,.32,.10)],[.042,.035],'timber',WOOD)
    return p
def plank():
    p=Part()
    blade(p,[(-.57,-.091),(.54,-.10),(.58,.08),(-.55,.10)],.052,'planks',WOOD,(.85,.76,.59))
    for x in [-.45,.43]:
        p.face('timber',[(x,.027,-.062),(x+.075,.027,-.04),(x+.04,.027,-.046)],tint=(.57,.42,.28))
    return p
def sheaf(flax=False):
    p=Part();rng=random.Random(10 if flax else 11)
    for i in range(13):
        x=-.32+rng.uniform(-.035,.035);z=rng.uniform(-.063,.063);y=rng.uniform(-.025,.025)
        end=(.30+rng.uniform(-.07,.07),y+rng.uniform(-.035,.035),z*1.65)
        shaft(p,[(x,y,z*.7),(.02,y*.7,z*.45),end],[.0048,.0044,.004],'thatch',(.72,.75,.40) if flax else (.97,.81,.39),5)
        if flax:
            for j in range(2):
                xx=end[0]-j*.024
                shaft(p,[(xx-.009,end[1],end[2]+j*.012),(xx+.009,end[1],end[2]+j*.012)],[.009,.004],'organic',(.51,.62,.84),5)
        else:
            shaft(p,[(end[0]-.05,end[1],end[2]),(end[0]+.055,end[1],end[2])],[.015,.008],'thatch',(.99,.86,.47),6)
    wraps(p,-.04,0,0,.043,.045,'leather',3)
    return p
def grass():
    p=Part();rng=random.Random(131)
    for i in range(16):
        z=rng.uniform(-.085,.085);y=rng.uniform(-.02,.04)
        p.face('organic',[(-.20,y,z*.4),(.065,y+.025,z*.65),(.24+rng.uniform(-.05,.04),y+.015,z),(.08,y+.017,z*.65+.014)],tint=(.55+.08*(i%3),.65,.30))
    wraps(p,-.09,0,0,.035,.031,'leather',2)
    return p
def berries():
    p=Part();rng=random.Random(12)
    for i in range(10):
        x=rng.uniform(-.06,.06);z=rng.uniform(-.06,.06);y=.02+(i%3)*.027
        rockshape(p,(x,y,z),(.022,.023,.023),'organic',(.55,.09+.025*(i%4),.15),i)
    for a in [0,2.1,4.2]:
        x=.11*math.cos(a);z=.11*math.sin(a)
        p.face('organic',[(0,.02,0),(x+.025,.022,z-.023),(x*1.3,.015,z*1.3),(x-.026,.025,z+.024)],tint=(.36,.52,.23))
    return p
def fish():
    p=Part()
    # Tapered fish body along X; scale colours from dark back to silver belly.
    pts=[(-.26,0,0),(-.16,0,0),(.02,0,0),(.16,0,0),(.23,0,0)]
    rings=[];dims=[(.018,.022),(.05,.07),(.068,.095),(.048,.068),(.022,.029)]
    for (x,y,z),(ry,rz) in zip(pts,dims):
        rings.append([(x,ry*math.sin(i*math.tau/10),rz*math.cos(i*math.tau/10)) for i in range(10)])
    for a,b in zip(rings,rings[1:]):
        for i in range(10):
            j=(i+1)%10;shade=.85 if i<5 else .57
            p.face('organic',[a[i],a[j],b[j],b[i]],tint=(shade*.84,shade,shade*.95))
    p.face('organic',rings[0][::-1],tint=(.48,.59,.56));p.face('organic',rings[-1],tint=(.80,.81,.73))
    p.face('organic',[(-.26,0,0),(-.36,0,-.095),(-.33,0,0),(-.36,0,.095)],tint=(.48,.60,.55))
    for z in [-1,1]:
        p.face('organic',[(.02,.02,z*.054),(-.065,.012,z*.14),(-.105,.02,z*.06)],tint=(.43,.55,.51))
    for y in [-.034,.034]:
        rockshape(p,(.182,y,.033),(.014,.008,.012),'iron',(.21,.24,.18),22)
    return p
def leather():
    p=Part();outline=[(-.31,-.21),(-.19,-.29),(.02,-.18),(.27,-.27),(.36,-.09),(.25,.04),(.33,.25),(.05,.22),(-.15,.29),(-.27,.12)]
    for i,(x,z) in enumerate(outline):
        xx,zz=outline[(i+1)%len(outline)];p.face('leather',[(0,.013,0),(x,.012+.013*(i%2),z),(xx,.012+.013*((i+1)%2),zz)],tint=(.78,.58,.37))
    return p
def meat():
    p=Part();rockshape(p,(0,0,0),(.17,.047,.105),'organic',(.72,.30,.27),7)
    for x in [-.08,-.02,.07]:
        p.face('organic',[(x,.041,-.055),(x+.02,.052,-.014),(x+.06,.042,.056),(x+.035,.044,.02)],tint=(.90,.70,.57))
    return p
HAND={'stone-axe':lambda:wedge_axe(True),'iron-axe':wedge_axe,'hammer':hammer,'pickaxe':pick,'shovel':shovel,'hoe':hoe,'sickle':sickle,'scythe':scythe,'fishing-rod':rod,'hand-saw':handsaw,'utility-knife':knife,'unlit-torch':torch}
STATIONS={'workbench':bench,'anvil':anvil,'grindstone':grindstone,'spinning-wheel':spinning_wheel}
ITEMS={'fishing-net':net,'stick':stick,'loose-stone':stone,'iron-ore':ore,'clay-lump':clay,'cut-log':timber,'wood-plank':plank,'wheat-sheaf':sheaf,'flax-bundle':lambda:sheaf(True),'grass-bundle':grass,'berries':berries,'river-fish':fish,'tanned-hide':leather,'raw-meat':meat}

def build_equipment(key,spec):
    grip=None;surfaces={}
    if key in HAND:
        p,pos,working,axis=HAND[key]();grip={'position':list(pos),'handleAxis':axis,'palmNormal':[0,1,0],'workingPoint':list(working)}
    elif key in STATIONS:p,surfaces=STATIONS[key]()
    else:p=ITEMS[key]()
    pts=[v for m in p.meshes.values() for v in m.p]
    lo=[min(v[i] for v in pts) for i in range(3)];hi=[max(v[i] for v in pts) for i in range(3)]
    for m in p.meshes.values():
        for v in m.p:v[1]-=lo[1]
    if grip:
        for k in ('position','workingPoint'):grip[k][1]-=lo[1]
    surfaces={k:v-lo[1] for k,v in surfaces.items()}
    w,d,h=2*max(abs(lo[0]),abs(hi[0])),2*max(abs(lo[2]),abs(hi[2])),hi[1]-lo[1]
    coll=[collider((hi[0]+lo[0])/2,(hi[2]+lo[2])/2,hi[0]-lo[0],hi[2]-lo[2])] if key in STATIONS else []
    return p,{'width':round(w,5),'depth':round(d,5),'height':round(h,5),'floorHeight':0,'colliders':coll,'surfaces':surfaces,
              'bounds':{'min':[round(lo[0],5),0,round(lo[2],5)],'max':[round(hi[0],5),round(h,5),round(hi[2],5)]},
              'grip':grip,**({'displaySurface':{'height':surfaces['top'],'bounds':[-BENCH_TOP_WIDTH/2+.045,BENCH_TOP_WIDTH/2-.045,-BENCH_TOP_DEPTH/2+.03,BENCH_TOP_DEPTH/2-.03]}} if key=='workbench' else {}),'kind':'handheld' if key in HAND else 'station' if key in STATIONS else 'resource' if key!='fishing-net' else 'equipment',
              'label':spec['label'],'category':spec['category'],'description':spec['description']}
