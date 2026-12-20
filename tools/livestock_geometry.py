"""Anatomical domestic animal profiles in the established +Y up/+Z forward format.
All geometry uses the original animal loft/material pipeline; no stock meshes.
"""
import math
import numpy as np
from wildlife_geometry import Animal,palette,solid,blend,DARK,CREAM,NOSE

BONE=(.62,.52,.34)
HOOF=(.075,.068,.059)

def loft(a,rows,col,sides=14):
    a.loft(rows,col,sides)

def anchors(a,spine,neck,head,tail):
    for key,point in [('spine',spine),('neck',neck),('head',head),('tail',tail)]:a.anchor(key,point)

def leg(a,key,rows,coat,foot='cloven'):
    """Shared landmark chains; domestic ungulates use actual single or split hooves."""
    a.loft(rows,coat,12)
    for i,n in enumerate(['root','upper','joint','lower','ankle','contact']):
        a.anchor(key+'.'+n,rows[round(i*(len(rows)-1)/5)][:3])
    x,y,z,r,d=rows[-1]
    if foot=='single':
        # Finite broad sole, angled coronet, rounded toe; no toe cleft.
        a.loft([(x,.006,z+.035,r*1.02,d*1.29),(x,.045,z+.024,r*1.12,d*1.38),(x,.086,z,r*.84,d*.96),(x,.112,z-.009,r*.66,d*.72)],solid(HOOF),12)
    else:
        for s in [-1,1]:
            a.loft([(x+s*r*.51,.005,z+.027,r*.49,d*1.06),(x+s*r*.51,.029,z+.026,r*.55,d*1.20),(x+s*r*.37,.059,z+.006,r*.40,d*.85),(x+s*r*.32,.076,z,r*.32,d*.65)],solid(HOOF),8)

def poultry(lod,rooster,surface=None):
    a=Animal(lod,surface)
    belly=palette((.31,.12,.047),(.57,.29,.098),(.64,.39,.21)) if not rooster else palette((.28,.080,.025),(.43,.13,.034),(.27,.09,.037))
    cape=palette((.48,.18,.036),(.66,.27,.055),(.76,.39,.13)) if rooster else palette((.46,.24,.085),(.61,.35,.13),(.72,.49,.26))
    wing=palette((.22,.12,.055),(.40,.23,.105),(.53,.31,.16)) if not rooster else palette((.10,.11,.08),(.29,.16,.053),(.43,.18,.04))
    tail=palette((.10,.15,.11),(.055,.093,.079),(.12,.14,.10)) if rooster else palette((.22,.13,.060),(.34,.22,.10),(.47,.29,.13))
    body=[(0,.26,-.265,.028,.036),(0,.29,-.20,.105,.115),(0,.30,-.08,.155,.165),(0,.305,.065,.151,.174),(0,.331,.17,.108,.138),(0,.36,.23,.050,.066)]
    loft(a,body,belly,18)
    nh=.55 if rooster else .485
    def neck_colour(p,n,f):return blend(belly(p,n,f),cape(p,n,f),min(1,max(0,(f-.08)*2.1)))
    loft(a,[(0,.31,.092,.035,.045),(0,.351,.151,.069,.079),(0,.39,.164,.092,.11),(0,nh-.11,.205,.070,.080),(0,nh-.053,.24,.046,.052),(0,nh,.250,.040,.039)],neck_colour if surface else cape,14)
    loft(a,[(0,nh,.214,.023,.035),(0,nh+.012,.265,.049,.051),(0,nh+.004,.316,.044,.038),(0,nh-.010,.338,.028,.023)],cape,14)
    # A wedge beak, not a spherical snout.
    loft(a,[(0,nh-.013,.329,.033,.025),(0,nh-.015,.361,.025,.018),(0,nh-.023,.402,.003,.004)],palette((.67,.39,.084),(.75,.46,.12),(.43,.24,.054)),10)
    a.anchor('nose',(0,nh-.023,.402));a.eyes(.042,nh+.014,.303,.010,(.35,.19,.045))
    red=palette((.52,.027,.019),(.62,.036,.020),(.43,.018,.013));red.surface='skin'
    top=nh+.053
    # Serrated comb with connected base and angled points; smaller in the hen.
    ch=.068 if rooster else .026
    loft(a,[(0,top-.009,.224,.009,.013),(0,top+.016,.25,.011,.023),(0,top+.018,.30,.011,.023),(0,top-.007,.336,.008,.011)],red,8)
    for i in range(4 if rooster else 3):
        z=.236+i*.026
        h=ch*(.70+.21*math.sin(i*.75))
        loft(a,[(0,top+.016,z,.011,.018),(0,top+h,z-.006,.006,.009),(0,top+h+.008,z-.01,.0018,.0018)],red,6)
    for s,k in [(-1,'L'),(1,'R')]:
        # Wattle is paired and hangs under the beak.
        a.ellipsoid((s*.019,nh-.046,.319),(.018,.037 if rooster else .021,.024),red,10)
        # Wing feathers share the curved shoulder; folded edge tapers backward.
        loft(a,[(s*.066,.345,.145,.017,.026),(s*.111,.331,.103,.037,.063),(s*.126,.318,.067,.047,.09),(s*.151,.292,-.045,.039,.095),(s*.131,.27,-.16,.022,.056),(s*.101,.242,-.219,.004,.009)],wing,14)
        for i in range(3):
            q=.015*i
            loft(a,[(s*(.14+q*.2),.326-q,.033-q,.016,.025),(s*(.164-q*.25),.296-q,-.048-q,.016,.028),(s*(.143-q*.5),.26-q,-.17-q,.009,.022),(s*.108,.235-q*.5,-.224-q,.002,.006)],wing,6)
        a.anchor('wing.'+k+'.root',(s*.10,.342,.145))
        a.anchor('wing.'+k+'.tip',(s*.101,.242,-.219))
        # Digitigrade tarsus and three toes; rear toe for the silhouette.
        feet=palette((.57,.30,.074),(.63,.37,.105),(.43,.22,.042));feet.surface='horn'
        rows=[(s*.077,.236,.045,.035,.037),(s*.086,.156,.017,.017,.019),(s*.088,.079,.015,.011,.012),(s*.088,.025,.035,.013,.013)]
        loft(a,rows,feet,10)
        for i,n in enumerate(['root','joint','ankle','contact']):a.anchor('leg.'+k+'.'+n,rows[i][:3])
        for t in [-1,0,1]:
            loft(a,[(s*.088,.022,.031,.010,.009),(s*.088+t*.025,.013,.070,.008,.007),(s*.088+t*.034,.010,.106,.0045,.005),(s*.088+t*.036,.008,.118,.002,.002)],feet,6)
        loft(a,[(s*.088,.022,.029,.008,.008),(s*.10,.012,-.010,.006,.006),(s*.11,.008,-.027,.0025,.003)],feet,6)
    # Rear fan: rooster has long sweeping sickle feathers, hen a compact uplifted tail.
    for i in range(5 if rooster else 4):
        x=(i-(2 if rooster else 1.5))*.024
        t=1-abs(x)/.075
        if rooster:
            h=.48+.13*t
            rows=[(x*.45,.33,-.166,.012,.010),(x,.395,-.227,.022,.012),
                  (x*1.25,.46,-.275,.027,.013),(x*1.48,h-.026,-.325,.025,.012),
                  (x*1.70,h,-.38,.020,.010),(x*1.85,h-.013,-.439,.015,.008),
                  (x*1.95,h-.066,-.477,.008,.005),(x*2.0,h-.13,-.501,.0016,.002)]
        else:
            h=.43+.049*t
            rows=[(x*.45,.33,-.166,.013,.010),(x,.375,-.225,.027,.014),(x*1.25,.414,-.277,.028,.011),
                  (x*1.5,h,-.329,.021,.009),(x*1.7,h-.014,-.365,.004,.004)]
        loft(a,rows,tail,10)
    anchors(a,(0,.31,0),(0,.39,.164),(0,nh,.266),(0,.33,-.166));return a

def pig(lod,boar,surface=None):
    a=Animal(lod,surface)
    coat=palette((.42,.19,.15),(.79,.43,.36),(.88,.58,.49)) if not boar else palette((.19,.135,.104),(.48,.30,.20),(.63,.44,.32))
    def skin(p,n,f):
        # Distinct domestic pigmentation; patch pattern follows continuous coordinates.
        patch=math.sin(p[2]*7+p[0]*11)+.46*math.cos(p[1]*9-p[0]*7)
        return blend(coat(p,n,f),(.17,.12,.09),max(0,min(1,(patch-.72)*1.9))*(.83 if boar else .25))
    def body_colour(p,n,f):
        return blend(skin(p,n,f),(.60,.32,.25),max(0,min(1,(p[2]-.80)/.20)))
    a.anatomy_colour=body_colour
    loft(a,[(0,.46,-.69,.052,.079),(0,.48,-.56,.243,.294),(0,.51,-.30,.30,.337),(0,.52,.03,.319,.352),(0,.54,.32,.285,.318),(0,.56,.49,.20,.237),(0,.55,.60,.075,.109)],skin,20)
    loft(a,[(0,.55,.38,.105,.12),(0,.55,.54,.208 if boar else .186,.219),(0,.51,.71,.169,.163),(0,.455,.85,.115,.107),(0,.433,.975,.105,.075)],coat,18)
    # Pale flattened rooting disc; dark inset nostrils.
    snout=palette((.51,.29,.23),(.60,.32,.25),(.69,.38,.30))
    a.ellipsoid((0,.434,.985),(.125,.080,.039),snout,16);a.anchor('nose',(0,.434,.985))
    for s in [-1,1]:a.ellipsoid((s*.047,.446,1.02),(.022,.017,.009),solid((.10,.047,.037)),8)
    a.eyes(.164 if boar else .155,.59,.70,.021)
    for s,k in [(-1,'L'),(1,'R')]:
        a.ear('ear.'+k,[(s*.116,.65,.54,.057,.034),(s*.155,.79,.56,.093,.041),(s*.214,.78 if boar else .72,.65,.074,.027),(s*.243,.71 if boar else .645,.735,.010,.011)],(.61,.36,.28),(.54,.25,.20))
        for name,rows in [('front',[(s*.11,.55,.36,.054,.064),(s*.169,.44,.36,.104,.103),(s*.198,.31,.38,.072,.070),(s*.20,.17,.38,.052,.050),(s*.20,.065,.40,.053,.046)]),('hind',[(s*.105,.52,-.43,.059,.068),(s*.165,.42,-.41,.115,.117),(s*.202,.30,-.35,.071,.077),(s*.20,.17,-.46,.047,.05),(s*.20,.065,-.42,.051,.048)])]:
            leg(a,name+'.'+k,rows,skin)
    # Actual spiral curl rather than separate ring. Taper at its free end.
    rows=[(0,.555,-.62,.025,.025),(0,.60,-.73,.023,.022)]
    for i in range(15):
        t=math.tau*i/14
        rows.append((.002+.069*math.sin(t),.652-.069*math.cos(t),-.75-.002*i,.021-.012*i/14,.020-.011*i/14))
    a.loft(rows,coat,8,join=False)
    anchors(a,(0,.54,0),(0,.55,.49),(0,.55,.62),(0,.555,-.62));return a

def cattle(lod,bull,surface=None):
    a=Animal(lod,surface)
    base=palette((.28,.095,.029),(.43,.19,.07),(.62,.32,.16)) if not bull else palette((.13,.055,.028),(.26,.11,.043),(.36,.16,.07))
    def coat(p,n,f):
        x,y,z=p
        # Broken natural cream markings, one continuous gradient field.
        patch=math.sin(5.1*z+2*x+1.5*y)+.48*math.cos(8.7*x-2.8*z+1.6*y)+.27*math.sin(11*z+5*x)
        threshold=1.15 if bull else .39
        return blend(base(p,n,f),(.85,.81,.67),max(0,min(1,(patch-threshold)*3.6)))
    def body_colour(p,n,f):
        c=coat(p,n,f)
        white=max(0,min(1,(.12-abs(p[0]))*10))*max(0,min(1,(p[2]-.95)/.45))
        c=blend(c,(.86,.81,.67),white*(.35 if bull else .91))
        return blend(c,(.83,.79,.65),max(0,min(1,(.25-p[1])/.25))*(.35 if bull else .76))
    a.anatomy_colour=body_colour
    depth=.40 if bull else .36
    loft(a,[(0,.99,-1.04,.044,.073),(0,.99,-.91,.30,.37),(0,1.02,-.58,.38,.42),(0,1.035,-.20,.375,.435),(0,1.12 if bull else 1.08,.23,.38 if bull else .34,depth+.05),(0,1.22 if bull else 1.14,.53,.39 if bull else .30,.43 if bull else .34),(0,1.13,.74,.24,.29),(0,1.11,.82,.07,.13)],coat,20)
    loft(a,[(0,1.10,.46,.069,.075),(0,1.14,.66,.25 if bull else .175,.24),(0,1.15,.76,.28 if bull else .215,.30),(0,1.21,.96,.225 if bull else .165,.217),(0,1.22,1.10,.13,.15)],base,18)
    # The deep dewlap hangs below the neck, without a separate sharp cap.
    loft(a,[(0,1.06,.62,.043,.055),(0,.985,.76,.091,.125),(0,.958,.87,.085,.10),(0,1.018,1.01,.041,.05),(0,1.08,1.08,.013,.017)],base,10)
    def face(p,n,f):
        x,y,z=p;white=max(0,min(1,(.12-abs(x))*10))
        return blend(base(p,n,f),(.86,.81,.67),white*(.35 if bull else .91))
    loft(a,[(0,1.24,.98,.07,.105),(0,1.30,1.13,.184 if bull else .166,.165),(0,1.24,1.30,.17,.143),(0,1.14,1.46,.142,.109),(0,1.10,1.57,.137,.079)],face,18)
    a.ellipsoid((0,1.102,1.576),(.156,.078,.049),palette((.20,.14,.13),(.25,.16,.15),(.36,.23,.20)),14,'skin' if surface else None);a.anchor('nose',(0,1.092,1.576))
    for s in [-1,1]:a.ellipsoid((s*.062,1.105,1.614),(.024,.019,.008),solid((.045,.027,.025)),8)
    a.eyes(.156 if bull else .148,1.325,1.275,.028)
    for s,k in [(-1,'L'),(1,'R')]:
        a.ear('ear.'+k,[(s*.135,1.34,1.13,.040,.025),(s*.24,1.34,1.095,.080,.038),(s*.34,1.315,1.06,.060,.026),(s*.39,1.30,1.066,.009,.010)],(.34,.15,.06),(.56,.33,.24))
        horn=[((s*.117,1.415,1.125),.048),((s*.215,1.47,1.105),.041),((s*(.37 if bull else .29),1.50,1.075),.032),((s*(.43 if bull else .33),1.57,1.11),.020),((s*(.45 if bull else .335),1.66 if bull else 1.635,1.14),.004)]
        a.antler(horn);a.anchor('horn.'+k+'.base',horn[0][0])
        def legcoat(p,n,f):return blend(coat(p,n,f),(.83,.79,.65),max(0,(.25-p[1])/.25)*(.35 if bull else .76))
        for name,rows in [('front',[(s*.13,1.15,.50,.075,.09),(s*.22,.93,.51,.15,.146),(s*.25,.72,.53,.097,.104),(s*.25,.47,.54,.053,.060),(s*.25,.24,.55,.040,.045),(s*.25,.065,.58,.062,.055)]),('hind',[(s*.14,1.00,-.72,.08,.095),(s*.22,.82,-.69,.17,.165),(s*.27,.57,-.58,.105,.109),(s*.27,.34,-.80,.053,.064),(s*.27,.18,-.76,.040,.046),(s*.27,.065,-.68,.062,.055)])]:
            leg(a,name+'.'+k,rows,legcoat)
    if not bull:
        # Small natural udder between hind legs; four teats, visual only.
        udder=palette((.55,.30,.23),(.63,.38,.30),(.69,.44,.36))
        a.ellipsoid((0,.559,-.52),(.18,.118,.22),udder,14)
        for x in [-.095,.095]:
            for z in [-.62,-.43]:
                loft(a,[(x,.487,z,.030,.030),(x,.42,z,.025,.024),(x,.382,z,.014,.017)],udder,8)
    tail=[(0,1.10,-.88,.044,.041),(0,.91,-1.06,.031,.033),(0,.64,-1.075,.023,.023),(0,.37,-1.08,.018,.02),(0,.28,-1.105,.036,.035),(0,.17,-1.11,.013,.019)]
    a.loft(tail,base,10,join=False)
    anchors(a,(0,1.05,0),(0,1.15,.76),(0,1.3,1.13),(0,1.1,-.88));return a

def sheep(lod,ram):
    a=Animal(lod)
    wool=palette((.68,.62,.48),(.78,.72,.57),(.81,.73,.57))
    fleece=lambda p,n,f:blend(wool(p,n,f),(.57,.51,.39),max(0,math.sin(p[2]*24+p[1]*17+math.sin(p[0]*29)))*.29)
    face=palette((.09,.085,.073),(.22,.19,.16),(.32,.27,.21)) if ram else palette((.25,.20,.15),(.43,.35,.25),(.56,.45,.33))
    body=[(0,.56,-.58,.039,.064),(0,.58,-.47,.244,.252),(0,.59,-.23,.288,.284),(0,.6,.04,.293,.294),(0,.61,.30,.268,.281),(0,.64,.45,.165,.183),(0,.64,.51,.049,.058)]
    rings=[]
    for i,(r,t) in enumerate(zip(body,body[1:])):
        rings.append(r)
        rings.append(tuple((u+v)*.5 for u,v in zip(r,t)))
    rings.append(body[-1])
    start=len(a.mesh.p);first_tri=len(a.mesh.i)
    loft(a,rings,fleece,30)
    points=np.array(a.mesh.p[start:]);norm=np.array(a.mesh.n[start:])
    # Continuous low-amplitude crimp with a stable world-space pattern at both LODs.
    for i,p in enumerate(points):
        w=.012*math.sin(p[2]*34+p[1]*18+math.sin(p[0]*33))+.006*math.cos(p[0]*38-p[2]*20)
        points[i]=p+norm[i]*w
    normals=np.zeros_like(points)
    for tri in np.array(a.mesh.i[first_tri:]).reshape(-1,3)-start:
        u,v,w=tri;normal=np.cross(points[v]-points[u],points[w]-points[u])
        for j in tri:normals[j]+=normal
    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-8)
    a.mesh.p[start:]=points.tolist();a.mesh.n[start:]=normals.tolist()
    loft(a,[(0,.63,.32,.083,.105),(0,.75,.43,.165,.173),(0,.86,.52,.112,.111),(0,.9,.59,.068,.072)],fleece,14)
    loft(a,[(0,.88,.48,.031,.052),(0,.91,.58,.107,.116),(0,.88,.69,.112,.099),(0,.83,.82,.068,.063),(0,.81,.889,.048,.044)],face,14)
    a.ellipsoid((0,.813,.89),(.058,.038,.026),solid((.18,.13,.10)),10);a.anchor('nose',(0,.813,.89));a.eyes(.103,.918,.696,.020)
    for s,k in [(-1,'L'),(1,'R')]:
        a.ear('ear.'+k,[(s*.075,.94,.572,.028,.023),(s*.15,.962,.546,.051,.024),(s*.212,.94,.526,.040,.020),(s*.253,.923,.52,.006,.006)],(.47,.39,.29),(.57,.36,.29))
        if ram:
            # A spiral horn swept off each side of the skull, through 300 degrees.
            horn=[]
            for i in range(15):
                t=i/14;angle=.8+t*math.tau*.86;r=.163*(1-.32*t)
                horn.append(((s*(.104+.10*math.sin(math.pi*t)+.035*t),.888+r*math.sin(angle),.58+r*math.cos(angle)),.041*(1-t)+.006))
            a.antler(horn);a.anchor('horn.'+k+'.base',horn[0][0])
        for name,rows in [('front',[(s*.12,.60,.31,.073,.09),(s*.17,.44,.34,.070,.077),(s*.18,.27,.34,.041,.044),(s*.18,.12,.36,.028,.031),(s*.18,.065,.37,.039,.038)]),('hind',[(s*.12,.59,-.40,.081,.09),(s*.18,.42,-.37,.073,.082),(s*.19,.26,-.47,.043,.045),(s*.19,.12,-.45,.029,.03),(s*.19,.065,-.41,.039,.036)])]:
            leg(a,name+'.'+k,rows,face)
    loft(a,[(0,.62,-.46,.065,.053),(0,.53,-.595,.071,.054),(0,.425,-.64,.028,.032)],fleece,10)
    anchors(a,(0,.60,0),(0,.75,.43),(0,.91,.58),(0,.62,-.46));return a

def goat(lod):
    a=Animal(lod)
    base=palette((.42,.21,.088),(.66,.40,.20),(.81,.69,.47))
    def coat(p,n,f):
        stripe=max(0,n[1])*.55
        return blend(base(p,n,f),(.19,.10,.049),stripe+max(0,(.18-p[1])/.18)*.52)
    loft(a,[(0,.59,-.64,.025,.05),(0,.61,-.51,.17,.206),(0,.63,-.25,.235,.225),(0,.645,.03,.235,.245),(0,.67,.30,.195,.237),(0,.68,.44,.12,.15),(0,.69,.50,.04,.07)],coat,18)
    loft(a,[(0,.68,.29,.069,.089),(0,.78,.44,.13,.149),(0,.93,.52,.095,.122),(0,1.012,.58,.062,.071)],coat,16)
    def face(p,n,f):return blend(base(p,n,f),(.79,.70,.52),max(0,-n[1])*.9)
    loft(a,[(0,.995,.49,.028,.04),(0,1.025,.58,.103,.112),(0,1.00,.70,.105,.090),(0,.96,.81,.063,.062),(0,.942,.90,.047,.042)],face,16)
    a.muzzle((0,.941,.902),(.050,.033,.026));a.eyes(.100,1.034,.72,.022,(.36,.24,.083))
    loft(a,[(0,.944,.79,.025,.024),(0,.895,.815,.034,.024),(0,.831,.827,.030,.019),(0,.759,.812,.016,.011),(0,.705,.803,.002,.004)],palette((.25,.14,.08),(.52,.35,.18),(.67,.54,.33)),10)
    for s,k in [(-1,'L'),(1,'R')]:
        a.ear('ear.'+k,[(s*.067,1.025,.575,.028,.019),(s*.143,1.016,.56,.049,.023),(s*.213,.991,.543,.033,.018),(s*.25,.974,.526,.004,.006)],(.49,.31,.16),(.64,.40,.30))
        horn=[((s*.067,1.097,.58),.038),((s*.099,1.16,.54),.031),((s*.133,1.25,.46),.025),((s*.15,1.32,.37),.016),((s*.152,1.345,.29),.004)]
        a.antler(horn);a.anchor('horn.'+k+'.base',horn[0][0])
        for name,rows in [('front',[(s*.10,.68,.34,.055,.065),(s*.15,.55,.35,.078,.081),(s*.16,.38,.35,.045,.046),(s*.16,.18,.37,.027,.033),(s*.16,.065,.39,.040,.039)]),('hind',[(s*.09,.62,-.43,.055,.065),(s*.16,.50,-.41,.098,.10),(s*.18,.32,-.31,.048,.052),(s*.18,.20,-.48,.033,.04),(s*.18,.065,-.41,.041,.038)])]:
            leg(a,name+'.'+k,rows,coat)
    loft(a,[(0,.69,-.53,.044,.041),(0,.75,-.64,.056,.043),(0,.86,-.68,.040,.037),(0,.92,-.65,.006,.007)],coat,10)
    anchors(a,(0,.645,0),(0,.78,.44),(0,1.025,.58),(0,.69,-.53));return a

def equine(lod,donkey):
    a=Animal(lod)
    base=palette((.29,.29,.25),(.45,.43,.36),(.66,.61,.48)) if donkey else palette((.27,.095,.031),(.43,.19,.067),(.52,.29,.14))
    mane=palette((.07,.064,.05),(.13,.12,.097),(.20,.17,.12)) if donkey else palette((.072,.031,.018),(.13,.054,.027),(.19,.089,.04))
    def coat(p,n,f):
        return blend(base(p,n,f),(.12,.115,.095),max(0,n[1])*.48 if donkey else max(0,(.42-p[1])/.42)*.9)
    loft(a,[(0,1.00,-1.10,.036,.068),(0,1.06,-.96,.245,.322),(0,1.09,-.66,.31,.388),(0,1.11,-.26,.282,.374),(0,1.125,.14,.258,.346),(0,1.17,.46,.277,.384),(0,1.20,.69,.219,.302),(0,1.19,.80,.076,.127)],coat,20)
    loft(a,[(0,1.12,.37,.065,.073),(0,1.19,.55,.174,.19),(0,1.28,.66,.227,.252),(0,1.46,.76,.179,.235),(0,1.65,.81,.126,.170),(0,1.78,.845,.085,.107)],coat,18)
    # Long equine wedge face, prominent cheeks, narrowing into a soft nose.
    def face(p,n,f):
        stripe=max(0,min(1,(.052-abs(p[0]))*30))*max(0,n[1])
        muzzle=max(0,min(1,(p[2]-1.08)*3.7))
        return blend(blend(base(p,n,f),(.88,.80,.65),stripe*(.13 if donkey else .95)),(.77,.73,.61) if donkey else (.27,.19,.15),muzzle*(.90 if donkey else .76))
    loft(a,[(0,1.77,.75,.039,.069),(0,1.80,.89,.126,.175),(0,1.70,1.06,.132,.160),(0,1.55,1.20,.103,.116),(0,1.456,1.32,.090,.077),(0,1.44,1.385,.087,.063)],face,18)
    a.ellipsoid((0,1.443,1.385),(.101,.064,.057),palette((.27,.24,.20),(.36,.30,.25),(.48,.39,.32)),14);a.anchor('nose',(0,1.443,1.385))
    for s in [-1,1]:a.ellipsoid((s*.065,1.461,1.411),(.022,.015,.015),solid((.048,.038,.031)),8)
    a.eyes(.117,1.76,1.06,.027)
    # Sculpted crest and hanging mane: one tapering ribbon-like loft supported by neck.
    if donkey:
        loft(a,[(0,1.43,.58,.03,.048),(0,1.62,.64,.039,.085),(0,1.80,.72,.045,.07),(0,1.88,.80,.039,.055),(0,1.90,.91,.01,.014)],mane,12)
    else:
        loft(a,[(0,1.39,.49,.045,.035),(.024,1.53,.54,.086,.105),(.039,1.70,.61,.076,.13),(.051,1.835,.73,.072,.099),(.036,1.92,.85,.045,.072),(.008,1.89,.97,.024,.025)],mane,14)
        for i in range(4):
            yy=1.79-.108*i;zz=.68-.057*i
            loft(a,[(.066,yy+.04,zz,.045,.045),(.109,yy-.052,zz+.019,.032,.043),(.122,yy-.198,zz+.055,.003,.008)],mane,8)
    for s,k in [(-1,'L'),(1,'R')]:
        end=2.19 if donkey else 2.03
        a.ear('ear.'+k,[(s*.07,1.87,.85,.034,.025),(s*.095,1.94,.817,.043,.030),(s*.13,end-.055,.80,.029,.021),(s*.142,end,.801,.004,.005)],(.36,.32,.26) if donkey else (.27,.112,.051),(.52,.35,.28))
        for name,rows in [('front',[(s*.10,1.21,.49,.061,.075),(s*.19,1.01,.47,.135,.135),(s*.22,.76,.47,.076,.080),(s*.22,.49,.49,.048,.056),(s*.22,.23,.51,.033,.04),(s*.22,.085,.53,.054,.052)]),('hind',[(s*.11,1.08,-.75,.074,.084),(s*.20,.93,-.72,.153,.151),(s*.24,.71,-.54,.100,.111),(s*.24,.47,-.86,.045,.054),(s*.24,.23,-.81,.034,.041),(s*.24,.085,-.72,.054,.052)])]:
            leg(a,name+'.'+k,rows,coat,'single')
    tail=[(0,1.14,-.97,.038,.043),(0,1.067,-1.08,.067,.066),(0,.92,-1.14,.083,.085),(0,.75,-1.17,.09,.09),(0,.55,-1.19,.080,.077),(0,.36,-1.18,.054,.058),(0,.22,-1.15,.006,.011)] if not donkey else [(0,1.12,-.98,.039,.04),(0,.91,-1.17,.024,.024),(0,.64,-1.20,.020,.021),(0,.40,-1.21,.026,.027),(0,.27,-1.19,.053,.043),(0,.17,-1.17,.008,.011)]
    loft(a,tail,mane,14)
    anchors(a,(0,1.11,0),(0,1.28,.66),(0,1.80,.89),(0,1.14,-.97));return a

BUILDERS={
 'hen':lambda l:poultry(l,False),'rooster':lambda l,surface=None:poultry(l,True,surface),
 'pig-sow':lambda l,surface=None:pig(l,False,surface),'pig-boar':lambda l:pig(l,True),
 'cow':lambda l:cattle(l,False),'bull':lambda l,surface=None:cattle(l,True,surface),
 'ewe':lambda l:sheep(l,False),'ram':lambda l:sheep(l,True),
 'goat':goat,'horse':lambda l:equine(l,False),'donkey':lambda l:equine(l,True)
}
