"""Original stylized human meshes. Metres, +Y up, +Z forward; shared anatomy."""
import math
from wildlife_geometry import Animal, solid, palette, blend
from human_face import build_face

SKIN=[(.63,.35,.22),(.39,.19,.11),(.79,.51,.35),(.52,.29,.17),(.25,.12,.073)]
HAIR=[(.12,.065,.036),(.061,.038,.026),(.32,.14,.046),(.42,.31,.17),(.47,.45,.39)]
LEATHER=(.16,.088,.05); BOOT=(.09,.063,.042); LINEN=(.62,.51,.35)

def shade(c,surface=None):
    colour=palette(blend(c,(1,1,1),.13),c,blend(c,(.045,.032,.026),.28))
    if surface:colour.surface=surface
    return colour
def tube(a,pts,c,sides=10,surface=None):
    a.loft([(*p,r,r*.86) for p,r in pts],shade(c,surface),sides)
def human(lod,spec):
    a=Animal(lod,spec.get('surfacePass'));h=spec['stature'];b=spec['build'];skin=SKIN[spec['skin']];hair=HAIR[spec['hairColor']]
    cloth=tuple(spec['cloth']);accent=tuple(spec['accent']); child=spec['age']=='child'
    def surface(c):
        if not a.surface:return None
        if c==skin:return 'skin'
        if c==hair:return 'hair'
        if c in (LEATHER,BOOT):return 'leather'
        if c in (cloth,accent,LINEN):return 'cloth'
        return 'skin' if sum((u-v)**2 for u,v in zip(c,skin))<.15 else 'smooth'
    def q(x,y,z): return (x*h,y*h,z*h)
    def loft(rows,c,s=16):a.loft([tuple(v*h for v in r) for r in rows],shade(c,surface(c)),s)
    def ell(x,y,z,rx,ry,rz,c,s=12):a.ellipsoid(q(x,y,z),q(rx,ry,rz),shade(c,surface(c)),s)
    def t(rows,c,s=8):tube(a,[(q(x,y,z),r*h) for x,y,z,r in rows],c,s,surface(c))
    def anchor(key,x,y,z):a.anchor(key,q(x,y,z))
    refined=bool(spec.get('bodyPass'))
    a.anatomy_regions={}
    def region(name,kind,material,c,parts):
        a.anatomy_regions[name]={'kind':kind,'material':material,'colour':shade(c,material),'parts':parts}
    waist=(.085 if refined else .090)*b; hip=.103*b; sh=(.121 if refined else .127)*b
    if refined and spec['role']=='Blacksmith':sh=.132*b
    shirt_parts=[]
    # Fully clothed torso, natural tapered waist, overlapping garment hem.
    if refined:
        # Tailored waist, ribcage and sloping trapezius, not a uniform barrel.
        loft([(0,.438,-.003,hip*1.19,.078),(0,.48,-.005,hip*1.12,.079),(0,.53,-.006,hip*.99,.071),
              (0,.578,-.005,waist,.064),(0,.62,-.006,waist*1.08,.071),(0,.675,.004,sh*.89,.083),
              (0,.710,.001,sh*.96,.077),(0,.744,-.005,sh,.061),(0,.770,-.007,.077*b,.046),(0,.787,-.004,.038,.034)],cloth,24)
        shirt_parts.append(a.surfaces[-1])
    else:loft([(0,.438,0,hip*1.23,.085),(0,.47,0,hip*1.19,.083),(0,.52,0,hip*1.10,.079),(0,.59,0,waist,.061),(0,.67,.005,sh*.89,.083),(0,.737,0,sh,.069),(0,.77,0,.085*b,.052),(0,.785,0,.041,.037)],cloth,20)
    # Lower hem silhouette differentiates skirts, tunics and artisan aprons.
    skirt=spec['outfit'] in ('dress','apron-dress','shawl')
    if skirt:
        if refined:
            # Sway and tapered fabric pleats rather than a rigid cylindrical skirt.
            def skirt_shape(p,theta,f):
                x,y,z=p;d=.010*b*(1-.70*f)*(0.65*math.sin(7*theta+.5*f)+.35*math.sin(11*theta+1.4*f))*h
                return (x+d*math.cos(theta)+.004*h*math.sin(f*math.pi),y+.005*h*math.sin(theta*3+.2)*(1-f)**3,z-d*math.sin(theta))
            rows=[(0,.113,0,.149*b,.108),(0,.15,-.003,.145*b,.103),(0,.23,-.005,.131*b,.095),(0,.33,-.005,.118*b,.090),(0,.43,0,hip*1.23,.086),(0,.51,0,hip*1.08,.077),(0,.55,0,waist*1.11,.068)]
            a.loft([tuple(v*h for v in row) for row in rows],shade(accent,'cloth'),32,deform=skirt_shape)
        else:loft([(0,.115,0,.130*b,.089),(0,.17,0,.129*b,.086),(0,.27,0,.120*b,.081),(0,.43,0,hip*1.25,.087),(0,.51,0,hip*1.13,.082),(0,.55,0,waist*1.12,.071)],accent,22)
    else:
        if refined:loft([(0,.409,-.003,hip*1.19,.080),(0,.433,-.003,hip*1.20,.082),(0,.462,-.003,hip*1.18,.083)],accent,18)
        else:loft([(0,.430,0,hip*1.25,.088),(0,.442,0,hip*1.25,.088),(0,.462,0,hip*1.23,.086)],accent,18)
    # Collar layered over neck; dark thin belt and buckle.
    loft([(0,.765,0,.040,.035),(0,.799,0,.033,.032),(0,.829,0,.036,.035)],skin,12)
    loft([(0,.755,0,.059,.043),(0,.776,0,.046,.037),(0,.787,0,.039,.035)],accent,14)
    if refined:loft([(0,.553,-.004,waist*1.10,.072),(0,.569,-.005,waist*1.085,.070),(0,.581,-.005,waist*1.08,.069)],LEATHER,18)
    else:loft([(0,.555,0,waist*1.08,.069),(0,.573,0,waist*1.07,.068),(0,.581,0,waist*1.05,.067)],LEATHER,18)
    ell(.005,.568,.071,.018,.011,.005,(.46,.34,.16),8)
    ell(.079*b,.514,.055,.029,.037,.018,LEATHER,10)
    if spec['outfit'] in ('apron','apron-dress'):
        # Apron is a curved front surface, not a second floating torso.
        loft([(0,.27,.092,.084*b,.008),(0,.33,.088,.083*b,.008),(0,.47,.091,.074*b,.009),(0,.56,.077,.063*b,.010),(0,.65,.085,.063*b,.009),(0,.72,.082,.064*b,.010)],LEATHER if spec['role']=='Blacksmith' else LINEN,16)
        for s in (-1,1):
            if refined:
                # Flat leather strap follows the trapezius from bib to upper back.
                loft([(s*.051,.704,.084,.007,.0028),(s*.053,.722,.077,.007,.0028),
                      (s*.054,.741,.061,.007,.0028),(s*.051,.754,.046,.007,.0028),
                      (s*.043,.768,.027,.007,.0028),(s*.038,.777,.003,.007,.0028),
                      (s*.041,.767,-.028,.007,.0028),(s*.053,.749,-.052,.007,.0028),
                      (s*.057,.724,-.067,.007,.0028),(s*.051,.690,-.078,.007,.0028)],LEATHER,10)
            else:t([(s*.054,.71,.083,.006),(s*.060,.755,.036,.006),(s*.041,.76,-.015,.006)],LEATHER)
    if spec['outfit'] in ('vest','shawl'):
        for s in (-1,1):
            t([(s*.050,.59,.069,.012),(s*.071,.69,.075,.022),(s*.088,.746,.048,.026),(s*.082,.765,-.013,.021)],accent,12)
        if spec['outfit']=='shawl':
            loft([(0,.69,-.034,.111*b,.042),(0,.739,-.016,.126*b,.064),(0,.77,0,.072,.050)],accent,18)
    for s,key in [(-1,'L'),(1,'R')]:
        x=.055*b*s
        # Legs and boots: leg silhouette remains proportional even for dresses.
        loft([(x,.065,-.005,.033,.027),(x,.15,-.004,.032,.037),(x,.25,.009,.039,.035),(x,.35,.002,.049,.047),(x,.49,0,.046,.043)],accent if not skirt else (.25,.22,.16),14)
        boot_start=len(a.surfaces)
        loft([(x,.023,.005,.039,.041),(x,.065,.005,.037,.045),(x,.112,-.003,.036,.037),(x,.15,-.004,.036,.038)],BOOT,12)
        ell(x,.026,.024,.041,.023,.070,BOOT,14)
        loft([(x,.006,.027,.037,.064),(x,.013,.027,.041,.070),(x,.022,.027,.041,.070)],BOOT,14)
        if refined:region('boot.'+key,'boot','leather',BOOT,a.surfaces[boot_start:])
        loft([(x,.139,-.003,.039,.039),(x,.149,-.003,.039,.040)],LEATHER,10)
        for keypart,xx,yy,zz in [('hip',x,.46,0),('knee',x,.267,.005),('ankle',x,.065,0),('foot',x,.023,.04)]:anchor(keypart+'.'+key,xx,yy,zz)
        # Continuous arm shape, cuff at different heights by profession.
        shoulder=sh*s;ex=(sh+.038)*s;wx=(sh+.068)*s
        roll=spec['sleeves']=='rolled'; end=.625 if roll else .435
        if refined:
            rows=[(s*sh*.59,.751,-.004,.043*b,.041),(s*sh*.88,.736,-.004,.048*b,.046),(s*(sh+.013),.690,-.004,.041*b,.037),(ex,.645,.002,.033*b,.032),(ex,.626,.002,.032*b,.030)]
            if not roll:rows.extend([(s*(sh+.045),.591,.006,.031,.030),(s*(sh+.059),.536,.011,.028,.026),(wx,.437,.020,.023,.022)])
            loft(rows,cloth,18);shirt_parts.append(a.surfaces[-1])
        else:loft([(s*sh*.64,.756,0,.036*b,.037),(s*sh*.93,.735,0,.047*b,.045),(s*(sh+.020),.69,-.001,.043*b,.041),(ex,.626,.002,.033*b,.032),*(([(s*(sh+.058),.53,.012,.028,.027),(wx,.435,.021,.023,.022)]) if not roll else [])],cloth,14)
        loft([(ex if roll else wx,end,.002 if roll else .021,.035 if roll else .026,.035 if roll else .025),(ex if roll else wx,end-.012,.003 if roll else .021,.034 if roll else .025,.033 if roll else .024)],accent,12)
        hand_start=len(a.surfaces)
        if refined and roll:loft([(ex,.628,.003,.029,.027),(s*(sh+.046),.601,.007,.032,.028),(s*(sh+.054),.555,.013,.028,.024),(wx,.444,.020,.018,.016),(wx,.416,.022,.017,.015)],skin,16)
        elif roll:loft([(ex,.627,.002,.029,.028),(s*(sh+.055),.548,.013,.027,.026),(wx,.416,.022,.018,.017)],skin,12)
        else:loft([(wx,.444,.021,.018,.018),(wx,.416,.022,.018,.017)],skin,10)
        if refined:loft([(wx,.427,.022,.017,.014),(wx,.408,.024,.020,.015),(wx,.390,.028,.021,.013),(wx,.382,.029,.019,.011)],skin,14)
        else:ell(wx,.397,.025,.022,.033,.015,skin,12)
        for i in range(4):
            xx=wx+s*(i-1.5)*.010
            if refined:
                length=[.029,.035,.033,.026][i];r=[.0058,.0060,.0058,.0050][i]
                t([(xx,.391,.028,r),(xx,.379,.029,r*.93),(xx-s*.001,.379-length*.52,.032,r*.82),(xx-s*.0015,.379-length,.038,r*.58)],skin,10)
            else:t([(xx,.389,.025,.0065),(xx,.365+(abs(i-1.5)*.004),.031,.0055),(xx-s*.001,.351+abs(i-1.5)*.006,.034,.0035)],skin,8)
        if refined:
            t([(wx-s*.016,.408,.029,.008),(wx-s*.023,.395,.036,.007),(wx-s*.025,.383,.040,.005),(wx-s*.021,.376,.042,.0035)],skin,10)
            region('arm.'+key,'arm','skin',skin,a.surfaces[hand_start:])
        else:t([(wx-s*.017,.405,.031,.010),(wx-s*.027,.388,.039,.008),(wx-s*.025,.374,.043,.004)],skin,8)
        for keypart,xx,yy,zz in [('shoulder',shoulder,.73,0),('elbow',ex,.626,.002),('wrist',wx,.435,.021),('palm',wx,.397,.025)]:anchor(keypart+'.'+key,xx,yy,zz)
    if refined:region('shirt','shirt','cloth',cloth,shirt_parts)
    # Head is a single shaped profile, not a spherical placeholder.
    hs=1.13 if child else 1; jaw=spec['jaw']; face_shift= -.014 if child else 0
    def hy(y):return .825+(y-.825)*hs+face_shift
    def he(x,y,z,rx,ry,rz,c,s=12):ell(x*hs,hy(y),z*hs,rx*hs,ry*hs,rz*hs,c,s)
    def ht(rows,c,s=10):t([(x*hs,hy(y),z*hs,r*hs) for x,y,z,r in rows],c,s)
    def hl(rows,c,s=20):loft([(x*hs,hy(y),z*hs,rx*hs,rz*hs) for x,y,z,rx,rz in rows],c,s)
    if spec.get('facePass'):
        build_face(a,h,hs,hy,jaw,skin,hair,spec['hair'],spec.get('beard'))
    else:hl([(0,.811,.012,.018,.028),(0,.828,.010,.039*jaw,.048),(0,.851,.004,.045*jaw,.055),(0,.877,0,.053,.056),(0,.901,-.003,.051,.054),(0,.928,-.004,.054,.056),(0,.954,-.009,.047,.05),(0,.973,-.009,.026,.032),(0,.980,-.009,.005,.008)],skin,24)
    for s in (-1,1):
        he(s*.050,.88,-.002,.010,.019,.012,skin)
        he(s*.054,.880,.005,.0035,.011,.005,blend(skin,(.24,.095,.06),.27),8)
        # Almond-shaped eyes are seated inside the orbital surface.
        if spec.get('facePass'):
            lid=blend(skin,(.24,.10,.07),.34)
            he(s*.022,.899,.0405,.012,.0046,.0045,lid,16)
            he(s*.022,.899,.0430,.0095,.0031,.0032,(.56,.52,.46),16)
            he(s*.022,.899,.0460,.0037,.0032,.0011,tuple(spec['eyes']),12)
            he(s*.022,.899,.0468,.0018,.0021,.0007,(.022,.015,.012),8)
            ht([(s*.013,.899,.043,.0009),(s*.022,.902,.046,.0011),(s*.031,.899,.040,.0008)],lid,10)
        elif a.surface:
            lid=blend(skin,(.25,.12,.07),.18)
            he(s*.022,.899,.043,.013,.0052,.0035,lid,14)
            he(s*.022,.899,.0465,.0098,.0033,.0020,(.55,.50,.44),14)
            he(s*.022,.899,.0482,.0036,.0031,.0012,tuple(spec['eyes']),12)
            he(s*.022,.899,.0492,.0018,.0021,.0008,(.022,.015,.012),8)
            ht([(s*.013,.899,.047,.001),(s*.022,.902,.049,.0012),(s*.031,.899,.044,.001)],lid,10)
            ht([(s*.013,.898,.0465,.0007),(s*.022,.896,.048,.0009),(s*.031,.899,.044,.0007)],skin,10)
        else:
            he(s*.022,.899,.043,.015,.006,.006,blend(skin,(.20,.09,.05),.20),12)
            he(s*.022,.899,.049,.0108,.0042,.0028,(.63,.58,.49),12)
            he(s*.022,.899,.0515,.0043,.0039,.0018,tuple(spec['eyes']),12)
            he(s*.022,.899,.053,.002,.0024,.001,(.022,.015,.012),8)
        if spec.get('facePass'):ht([(s*.009,.912,.055,.0012),(s*.022,.914,.052,.0017),(s*.034,.911,.044,.001)],hair)
        else:ht([(s*.009,.912,.050,.0012),(s*.022,.914,.048,.0019),(s*.034,.911,.041,.001)],hair)
    if not spec.get('facePass'):
        ht([(0,.910,.050,.0035),(0,.891,.054,.006),(0,.876,.063,.009),(0,.873,.058,.006)],skin,12)
        for s in (-1,1):he(s*.008,.872,.06,.005,.003,.005,skin,10)
    lip=blend(skin,(.34,.09,.073),.48)
    if spec.get('facePass'):
        ht([(-.015,.850,.055,.0008),(0,.849,.0595,.0015),(.015,.850,.055,.0008)],lip)
    else:
        ht([(-.015,.850,.055,.0011),(0,.849,.061,.0017),(.015,.850,.055,.0011)],lip)
        he(0,.846,.058,.012,.0025,.0024,blend(skin,lip,.42),10)
    # Sculpted hair masses, sideburns and style-specific braids/caps.
    style=spec['hair']
    if style!='bald':
        if not spec.get('facePass') or style=='cap':
            hl([(0,.919,-.012,.054,.052),(0,.942,-.012,.057,.061),(0,.967,-.012,.049,.055),(0,.987,-.013,.021,.025),(0,.991,-.013,.003,.005)],hair,32 if a.surface else 22)
            he(0,.921,-.036,.051,.043,.030,hair,16)
            for s in (-1,1):
                ht([(s*.039,.952,.020,.017),(s*.049,.927,.023,.012),(s*.049,.904,.017,.007),(s*.046,.882,.006,.003)],hair,10)
        if style in ('bun','braid','bob'):
            he(0,.926,-.049,.053,.048,.027,hair,16)
        if style=='bun':he(0,.932,-.071,.029,.030,.021,hair,14)
        elif style=='braid':
            for s in [-1,1]:
                if spec.get('facePass'):
                    ht([(s*(.043+.002*math.sin(i*2)),.918-i*.012,-.037+.002*i,.016-i*.0009) for i in range(11)],hair,16)
                    ht([(s*.047,.80,-.018,.008),(s*.046,.789,-.015,.007),(s*.045,.784,-.013,.006)],accent,10)
                else:
                    for i in range(6):he(s*(.043+.003*math.sin(i*1.5)),.913-i*.023,-.020,.014-i*.001,.017,.013-i*.0009,hair,10)
        elif style=='bob':
            for s in [-1,1]:he(s*.042,.882,-.024,.019,.043,.027,hair,14)
        elif style=='swept':
            he(-.018,.961,.010,.033,.024,.042,blend(hair,(.58,.33,.13),.08),16)
        elif style=='cap':
            hl([(0,.936,-.004,.058,.062),(0,.950,-.004,.058,.062),(0,.974,-.006,.049,.05),(0,.985,-.008,.017,.02)],accent,20)
            he(0,.941,.049,.051,.006,.022,accent,14)
    else:
        for s in [-1,1]:he(s*.046,.925,-.021,.010,.030,.035,hair,12)
    if spec.get('beard'):
        if not spec.get('facePass'):hl([(0,.811,.015,.020,.031),(0,.822,.021,.040,.040),(0,.840,.017,.042,.043),(0,.851,.004,.045,.036)],hair,18)
        if spec.get('facePass'):
            ht([(-.018,.854,.051,.0011),(-.009,.859,.055,.002),(0,.860,.058,.0017),(.009,.859,.055,.002),(.018,.854,.051,.0011)],hair,14)
        elif a.surface:
            # A continuous tapered moustache follows the upper lip instead of floating lobes.
            ht([(-.025,.852,.049,.002),(-.015,.859,.056,.0035),(0,.861,.059,.003),(.015,.859,.056,.0035),(.025,.852,.049,.002)],hair,14)
        else:
            for s in [-1,1]:ht([(s*.009,.860,.059,.005),(s*.024,.856,.042,.006),(s*.036,.844,.029,.006)],hair,10)
    anchor('pelvis',0,.48,0);anchor('spine',0,.64,0);anchor('neck',0,.791,0);anchor('head',0,hy(.907),0);anchor('eyes',0,hy(.899),.053*hs)
    return a

def first_person(lod,spec):
    a=Animal(lod,spec.get('surfacePass'));s=-1 if spec['side']=='left' else 1;grip=spec['pose']=='grip';skin=SKIN[2];cloth=(.27,.32,.20)
    def mat(c):return ('skin' if c==skin else 'cloth' if c==cloth else 'leather' if c==LEATHER else 'smooth') if a.surface else None
    a.anatomy_colour=shade(skin,'skin') if a.surface else None
    def lo(rows,c,n=16):a.loft([(x*s,y,z,rx,ry) for x,y,z,rx,ry in rows],shade(c,mat(c)),n)
    def e(x,y,z,rx,ry,rz,c,n=12):a.ellipsoid((s*x,y,z),(rx,ry,rz),shade(c,mat(c)),n)
    def t(rows,c,n=10):tube(a,[((s*x,y,z),r) for x,y,z,r in rows],c,n,mat(c))
    # Grip origin is deliberately NOT grounded. Tool handle +X, palm normal +Y.
    # Sleeve/forearm taper naturally from off-camera elbow toward wrist.
    lo([(0,-.043,-.49,.058,.054),(0,-.042,-.40,.061,.052),(0,-.040,-.28,.048,.043),(0,-.038,-.20,.035,.031)],cloth,20)
    lo([(0,-.038,-.217,.042,.035),(0,-.038,-.186,.038,.034)],LEATHER,18)
    lo([(0,-.038,-.197,.031,.025),(0,-.036,-.14,.029,.023),(0,-.031,-.089,.029,.020),(0,-.032,-.052,.043,.022),(0,-.034,.003,.044,.024),(0,-.028,.031,.036,.019)],skin,20)
    if a.surface:
        e(0,-.030,.009,.041,.021,.035,skin,16)
    for i,x in enumerate([-.034,-.011,.012,.034]):
        length=[.079,.094,.101,.086][i];r=[.0095,.012,.012,.011][i]
        if grip:
            rows=[(x,-.029,.024,r),(x,-.002,.046,r),(x,.028,.036,r*.93),(x,.038,.010,r*.82),(x,.022,-.012,r*.68)]
            nail=(x,.034,-.008,r*.60,.003,.009)
        else:
            rows=[(x,-.027,.022,r),(x*1.15,-.022,.022+length*.48,r),(x*1.25,-.016,.022+length*.78,r*.85),(x*1.28,-.012,.022+length,r*.63)]
            nail=(x*1.28,-.006,.014+length,r*.57,.0028,.010)
        t(rows,skin,14)
        e(*nail,blend(skin,(.86,.59,.43),.46),10)
        a.anchor('finger.'+str(i+1),[s*rows[-1][0],rows[-1][1],rows[-1][2]])
    thumb=[(.035,-.035,-.020,.018),(.061,-.017,.006,.014),(.065,.016,.023,.013),(.043,.025,.015,.010)] if grip else [(.035,-.034,-.019,.018),(.062,-.021,-.001,.014),(.082,-.015,.026,.011),(.091,-.008,.046,.008)]
    t(thumb,skin,14);a.anchor('thumb',[s*thumb[-1][0],thumb[-1][1],thumb[-1][2]])
    e(.026,-.023,-.016,.022,.023,.031,skin,14)
    for k,p in {'wrist':(0,-.034,-.095),'palm':(0,-.033,-.019),'elbow':(0,-.043,-.47),'grip':(0,0,0)}.items():a.anchor(k,p)
    return a
