"""Metre-scale standalone exterior village props, shared materials and geometry."""
import math, random
from architecture_geometry import Part
from production_geometry import lathe, log
from prop_geometry import softbox, lantern
from agriculture_geometry import collider

TAU=math.tau
WOOD=(.89,.81,.67)
IRON=(.62,.62,.56)
def stave_barrel(p, open_top=False):
    r,h=.32,.72;n=14
    rings=[(0,r*.81),(.095,r*.94),(.36,r),(.62,r*.94),(h,r*.82)]
    # Each stave has its own slight bevel/shading and narrow, dark join.
    for i in range(n):
        a=TAU*i/n+.009;b=TAU*(i+1)/n-.009
        tint=(.80+.035*(i%4),.76+.025*(i%3),.61+.03*(i%2))
        for (y,rad),(yy,rr) in zip(rings,rings[1:]):
            p.face('planks',[(rad*math.cos(a),y,rad*math.sin(a)),(rr*math.cos(a),yy,rr*math.sin(a)),(rr*math.cos(b),yy,rr*math.sin(b)),(rad*math.cos(b),y,rad*math.sin(b))],[(0,y),(0,yy),(.20,yy),(.20,y)],tint)
    lathe(p,'timber',(0,0,0),[(0,r*.79),(.09,r*.91),(.36,r*.976),(.63,r*.91),(h,r*.80)],n,(.48,.42,.33),False)
    for y,rad in [(.115,r*.956),(.574,r*.962)]:
        lathe(p,'iron',(0,y,0),[(0,rad+.007),(.052,rad+.007)],n,IRON,False)
    rim=r*.82
    if open_top:
        lathe(p,'planks',(0,0,0),[(h,rim),(h,rim-.036),(.58,r*.84),(.17,r*.68),(.065,r*.64)],n,(.60,.53,.41),False)
        lathe(p,'planks',(0,.060,0),[(0,r*.64),(.006,r*.64)],n,(.51,.46,.36))
    else:
        lathe(p,'planks',(0,h-.028,0),[(0,rim),(.015,rim)],n,(.96,.89,.70))
        for z in [-.14,-.07,0,.07,.14]:
            half=math.sqrt(rim**2-z*z)*.95;p.box('timber',(0,h-.01,z),(2*half,.012,.008),(.45,.37,.27))
    lathe(p,'timber',(0,h-.027,0),[(0,rim+.006),(.031,rim+.006),(.031,rim-.023)],n,WOOD,False)

def crate(p):
    # Open cavity, slatted walls and distinct end handles.
    for x in [-.28,-.14,0,.14,.28]:p.box('planks',(x,.045,0),(.132,.09,.54),WOOD)
    for x in [-.36,.36]:
        for z in [-.28,.28]:p.box('timber',(x,.25,z),(.079,.50,.078),(.73,.65,.49))
    for i in range(3):
        y=.12+i*.147
        for z in [-.285,.285]:p.box('planks',(0,y,z),(.74,.133,.045),(.86+i*.025,.79,.63))
        for x in [-.36,.36]:
            if i==2:
                for z in [-.205,.205]:p.box('planks',(x,y,z),(.043,.133,.16),WOOD)
                p.box('planks',(x,y+.052,0),(.043,.03,.26),WOOD)
            else:p.box('planks',(x,y,0),(.043,.133,.54),WOOD)
    for z in [-.30,.30]:p.box('timber',(0,.49,z),(.81,.075,.07),WOOD)

def basket(p):
    # Opaque tapered weave plus individual band relief, hollow interior, cane handle.
    n=12;profile=[(0,.145),(.065,.22),(.19,.265),(.29,.257)]
    lathe(p,'thatch',(0,0,0),profile+[(.29,.232),(.18,.237),(.055,.16)],n,(.90,.70,.41),False)
    lathe(p,'thatch',(0,.03,0),[(0,.15),(.025,.15)],n,(.72,.54,.31))
    for row in range(6):
        y=.04+row*.045;rad=.19+.07*math.sin(y/.29*math.pi/2)
        for i in range(n):
            a=TAU*(i+(row%2)*.5)/n;b=a+TAU/n
            p.face('thatch',[(rad*math.cos(a),y,rad*math.sin(a)),(rad*math.cos(b),y,rad*math.sin(b)),(rad*math.cos(b),y+.033,rad*math.sin(b)),(rad*math.cos(a),y+.033,rad*math.sin(a))],tint=(.88+.04*((row+i)%3),.69,.44))
    lathe(p,'timber',(0,.27,0),[(0,.274),(.035,.274),(.037,.233)],n,(.92,.76,.52),False)
    for i in range(12):
        a=math.pi*i/12;b=math.pi*(i+1)/12
        p.beam((.244*math.cos(a),.28+.28*math.sin(a),0),(.244*math.cos(b),.28+.28*math.sin(b),0),.035,.031,mat='timber',tint=(.99,.84,.55))

def sack(p):
    lathe(p,'linen',(0,0,0),[(0,.19),(.05,.26),(.25,.28),(.43,.25),(.56,.16),(.63,.09),(.69,.13)],12,(.80,.71,.52))
    lathe(p,'leather',(0,.606,0),[(0,.098),(.027,.098)],12,(.72,.61,.41),False)
    p.beam((-.04,.62,.065),(-.15,.52,.12),.024,.022,mat='leather',tint=(.80,.66,.49))
    p.beam((.02,.62,.08),(.09,.51,.14),.024,.022,mat='leather',tint=(.80,.66,.49))
    # Small contrasting stitching on one side, no modern printed logos.
    for i in range(7):p.box('linen',(.08,.105+i*.064,.257),(.025,.022,.01),(.56,.46,.32),yaw=.15)

def hay(p):
    softbox(p,'thatch',0,0,0,1.06,.43,.64,(1,.86,.48),.085)
    rng=random.Random(61)
    for i in range(34):
        x=rng.uniform(-.49,.49);z=rng.uniform(-.29,.29);y=.43+rng.uniform(-.013,.018)
        p.face('thatch',[(x-.065,y,z),(x+.074,y,z+.014),(x+.057,y+.01,z+.023)],tint=(.99,.89,.57))
    for x in [-.31,.31]:
        for y,z,w,h,d in [(.45,0,.035,.022,.65),(.22,-.322,.035,.43,.021),(.22,.322,.035,.43,.021)]:
            p.box('leather',(x,y,z),(w,h,d),(.52,.39,.22))

def firewood(p):
    rng=random.Random(112)
    for row,n in enumerate([5,4,3]):
        for i in range(n):
            x=(i-(n-1)/2)*.25+rng.uniform(-.015,.015);y=.139+row*.232
            log(p,(x,y,-.38+rng.uniform(-.045,.045)),(x+.025,y+.012,.38+rng.uniform(-.055,.055)),.135)
    for x in [-.64,.64]:p.beam((x,0,-.31),(x,.77,-.31),.11,.115)

def chopping(p):
    log(p,(0,.015,0),(0,.48,0),.30)
    log(p,(.015,.55,0),(.02,.72,0),.108)
    # Worn cut top with short radial checking marks.
    for i in range(5):
        a=i*TAU/5;p.face('timber',[(.16*math.cos(a),.481,.16*math.sin(a)),(.29*math.cos(a+.025),.481,.29*math.sin(a+.025)),(.29*math.cos(a-.025),.481,.29*math.sin(a-.025))],tint=(.44,.34,.23))

def wheel(p,x,y,z,r,th=.09):
    # Wheel lies in the YZ plane around X axle. Open spokes, iron tyre.
    n=14
    for i in range(n):
        a=TAU*i/n;b=TAU*(i+1)/n
        def v(side,rr,ang):return(x+side,y+rr*math.cos(ang),z+rr*math.sin(ang))
        for side in [-th/2,th/2]:
            p.face('timber',[v(side,r,a),v(side,r,b),v(side,r-.075,b),v(side,r-.075,a)],tint=WOOD)
        p.face('timber',[v(-th/2,r-.075,a),v(th/2,r-.075,a),v(th/2,r-.075,b),v(-th/2,r-.075,b)],tint=WOOD)
        p.face('iron',[v(-th/2,r,a),v(th/2,r,a),v(th/2,r,b),v(-th/2,r,b)],tint=IRON)
    for i in range(7):
        a=TAU*i/7;p.beam((x,y,z),(x,y+(r-.045)*math.cos(a),z+(r-.045)*math.sin(a)),.055,.065)
    log(p,(x-.09,y,z),(x+.09,y,z),.105)

def wheelbarrow(p):
    wheel(p,0,.29,-.84,.29,.085)
    for side in [-1,1]:
        p.beam((side*.055,.30,-.88),(side*.32,.73,.94),.075,.085)
        p.beam((side*.28,0,.25),(side*.23,.48,.16),.085,.085)
    p.box('planks',(0,.49,-.11),(.53,.085,.96),WOOD)
    for s in [-1,1]:
        p.face('planks',[(s*.27,.53,-.59),(s*.27,.53,.37),(s*.38,.79,.44),(s*.38,.79,-.67)],tint=WOOD)
        p.beam((s*.38,.79,-.67),(s*.38,.79,.44),.068,.06)
    for z in [-.59,.37]:
        s=-1 if z<0 else 1;p.face('planks',[(-.27,.53,z),(.27,.53,z),(.38,.79,z+s*.08),(-.38,.79,z+s*.08)],tint=(.86,.75,.57))
    p.beam((-.28,.52,.31),(.28,.52,.31),.09,.08)

def cart(p):
    for x in [-.75,.75]:wheel(p,x,.55,-.01,.55,.14)
    p.beam((-.84,.55,-.01),(.84,.55,-.01),.105,.105,mat='iron')
    for x in [-.45,.45]:
        p.beam((x,.65,-1.0),(x,.65,1.08),.16,.15)
        p.beam((x,.65,-.84),(x*.62,.84,-1.98),.095,.095)
        p.beam((x,0,.82),(x,.65,.72),.10,.10)
    for i in range(6):p.box('planks',(0,.76,-.88+(i+.5)*1.76/6),(1.26,.10,.283),(.89-.015*(i%3),.78,.59))
    for x in [-.65,.65]:
        for z in [-.86,0,.86]:p.beam((x,.73,z),(x,1.16,z),.08,.08)
        for y in [.88,1.07]:p.box('planks',(x,y,0),(.07,.14,1.84),WOOD)
    for z in [-.92,.92]:
        p.box('planks',(0,.98,z),(1.28,.35,.06),WOOD)

def laundry(p):
    for x in [-1.66,1.66]:
        p.beam((x,0,0),(x,2.17,0),.115,.14)
    def rope_y(x):return 2.13-.13*(1-(x/1.66)**2)
    for i in range(12):
        a=-1.66+i*3.32/12;b=a+3.32/12
        p.beam((a,rope_y(a),0),(b,rope_y(b),0),.018,.018,mat='leather')
    # Three shaped panels (not flat rectangular cards), wide clear centre.
    for x,w,h,tint in [(-1.17,.65,.74,(.90,.89,.73)),(-.53,.48,.49,(.43,.58,.61)),(1.05,.83,.85,(.75,.40,.28))]:
        for i in range(7):
            a=x-w/2+i*w/7;b=a+w/7
            def pt(v,f):
                wave=math.sin((v-x)*21)*.055*f
                return (v,rope_y(v)-f*(h+.025*math.cos(v*13)),wave+f*.08)
            p.face('linen',[pt(a,0),pt(b,0),pt(b,1),pt(a,1)],[(i/7,0),((i+1)/7,0),((i+1)/7,1),(i/7,1)],tint)
        for u in [x-w*.36,x+w*.36]:p.box('timber',(u,rope_y(u),.012),(.033,.072,.038),(.89,.75,.55))

def signpost(p):
    p.beam((0,0,0),(0,2.63,0),.16,.16)
    for y,s,color in [(2.43,1,(.55,.66,.45)),(2.08,-1,(.59,.40,.26))]:
        # Wooden directional boards without placeholder lettering.
        pts=[(-.63,y-.125,.10),(.37,y-.125,.10),(.64,y,.10),(.37,y+.125,.10),(-.63,y+.125,.10)]
        pts=[(x*s,yy,z) for x,yy,z in pts]
        # convex polygon thickness via extruded sides
        p.face('planks',pts,tint=color);back=[(x,yy,z-.065) for x,yy,z in pts];p.face('planks',back[::-1],tint=color)
        for a,b,c,d in zip(pts,pts[1:]+pts[:1],back[1:]+back[:1],back):p.face('timber',[a,b,c,d],tint=WOOD)
        for xx in [-.10,.10]:p.box('iron',(xx,y,.109),(.026,.026,.016),IRON)
    p.box('timber',(0,2.63,0),(.20,.08,.20),WOOD)

def street_lantern(p):
    p.box('masonry',(0,.09,0),(.34,.18,.34),(.76,.72,.63))
    p.beam((0,.10,0),(0,2.63,0),.16,.16)
    p.beam((0,2.52,0),(.54,2.52,0),.09,.09)
    p.beam((.02,2.12,0),(.43,2.48,0),.065,.065)
    p.beam((.5,2.54,0),(.5,2.39,0),.027,.027,mat='iron')
    q=Part();lantern(q);p.add(q,(.5,2.03,0))
    p.box('timber',(0,2.65,0),(.22,.10,.22),WOOD)

def outdoor_bench(p):
    for x in [-.63,.63]:
        for z in [-.20,.20]:p.beam((x,0,z),(x,.47,z*.81),.13,.13)
        p.beam((x,.39,-.22),(x,.39,.22),.105,.11)
        p.beam((x,.38,-.18),(x,.96,-.25),.10,.11)
    for z in [-.17,0,.17]:p.box('planks',(0,.46,z),(1.72,.085,.157),WOOD)
    for y in [.67,.87]:p.box('planks',(0,y,-.245),(1.62,.14,.075),WOOD)
    p.beam((-.66,.22,0),(.66,.22,0),.10,.10)

def trough(p):
    # Hollow trough with watertight end pieces and visible stave grain.
    for x in [-.57,.57]:
        p.beam((x,0,-.30),(x,.34,-.16),.11,.12)
        p.beam((x,0,.30),(x,.34,.16),.11,.12)
    p.box('planks',(0,.30,0),(1.58,.12,.40),WOOD)
    for s in [-1,1]:
        p.face('planks',[(-.79,.35,s*.19),(.79,.35,s*.19),(.82,.68,s*.33),(-.82,.68,s*.33)],tint=WOOD)
        p.face('planks',[(-.79,.35,s*.22),(-.82,.68,s*.37),(.82,.68,s*.37),(.79,.35,s*.22)],tint=(.78,.70,.57))
        p.beam((-.85,.68,s*.35),(.85,.68,s*.35),.07,.07)
    for x in [-.80,.80]:
        p.face('planks',[(x,.34,-.20),(x,.34,.20),(x,.67,.35),(x,.67,-.35)],tint=WOOD)
        p.beam((x,.67,-.36),(x,.67,.36),.075,.075)
    # Static water surface; no wave simulation or refraction.
    p.face('linen',[(-.76,.48,-.24),(-.76,.48,.24),(.76,.48,.24),(.76,.48,-.24)],tint=(.34,.48,.39))

BUILDERS={'barrel':lambda p:stave_barrel(p),'open-barrel':lambda p:stave_barrel(p,True),
          'slatted-crate':crate,'wicker-basket':basket,'grain-sack':sack,'hay-bale':hay,
          'firewood-stack':firewood,'chopping-block':chopping,'wheelbarrow':wheelbarrow,
          'handcart':cart,'laundry-line':laundry,'direction-sign':signpost,
          'street-lantern':street_lantern,'outdoor-bench':outdoor_bench,'water-trough':trough}

def build_outdoor(key,spec):
    p=Part();BUILDERS[key](p)
    points=[v for m in p.meshes.values() for v in m.p]
    lo=[min(v[i] for v in points) for i in range(3)]
    hi=[max(v[i] for v in points) for i in range(3)]
    # Floor-origin only. X/Z preserved for authored post and wheel coordinates.
    for m in p.meshes.values():
        for v in m.p:v[1]-=lo[1]
    width,depth,height=(hi[0]-lo[0],hi[2]-lo[2],hi[1]-lo[1])
    coll=spec.get('colliders')
    if coll is None:coll=[collider((hi[0]+lo[0])*.5,(hi[2]+lo[2])*.5,width,depth)]
    # Conservative symmetrical exclusion bounds for asymmetric silhouettes.
    width=2*max(abs(lo[0]),abs(hi[0]));depth=2*max(abs(lo[2]),abs(hi[2]))
    return p,{'width':round(width,5),'depth':round(depth,5),'height':round(height,5),'floorHeight':0,
              'colliders':coll,'category':spec['category'],'description':spec['description'],'label':spec['label']}
