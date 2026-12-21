"""Original stylized-naturalist wildlife geometry: metres, +Y up, +Z forward.

One smooth, densely shaped elliptical loft primitive builds torsos, articulated
limbs, heads, ears and tails. Marking gradients are in model space; one shared
material, no transparency, and the same profile and landmark data at both LODs.
"""
import math
import numpy as np
from asset_geometry import Mesh,vec,unit
from surface_atlas import uv as surface_uv

def mix(a,b,t):
    return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def blend(a,b,t): return mix(a,b,max(0,min(1,t)))
def palette(top,side,belly):
    def colour(p,n,f):
        return blend(side,top,n[1]) if n[1]>=0 else blend(side,belly,-n[1])
    return colour
def solid(c):
    def colour(p,n,f):return c
    colour.surface='smooth'
    return colour
DARK=(.048,.035,.025); EYE=(.046,.025,.013); NOSE=(.037,.029,.027)
CREAM=(.75,.65,.46); HORN=(.53,.43,.30)
DEER=palette((.24,.105,.038),(.42,.20,.078),(.78,.59,.32))
DOE=palette((.37,.22,.12),(.53,.33,.18),(.82,.69,.46))
FOX=palette((.45,.105,.024),(.72,.22,.045),(.91,.82,.61))
WOLF=palette((.19,.19,.16),(.40,.39,.32),(.65,.60,.47))
BOAR=palette((.085,.068,.055),(.24,.18,.13),(.30,.22,.16))
HARE=palette((.27,.21,.13),(.48,.35,.20),(.77,.66,.48))
BADGER=palette((.20,.21,.20),(.41,.42,.39),(.15,.14,.13))

class Animal:
    def __init__(self,lod,surface=None,natural_eyes=False):
        self.mesh=Mesh();self.lod=lod;self.anchors={};self.surfaces=[];self.surface=surface;self.anatomy_colour=None;self.natural_eyes=natural_eyes
    def anchor(self,key,p):self.anchors[key]=list(p)
    def loft(self,profile,colour,sides=14,surface=None,join=True,deform=None):
        """Profile rows: x,y,z, lateral radius, orthogonal radius.
        Normals are area-weighted, with a continuous shading field; not solid
        primitives stuck together as toys. Ends are capped at the authored rings.
        """
        material=surface or getattr(colour,'surface',None) or self.surface
        if deform is None and self.surface and not self.lod and len(profile)>=5 and (sides>=16 or (material=='feather' and sides>=10)):
            # Interpolated profile rings smooth major silhouettes without altering authored joint anchors.
            source=np.asarray(profile,dtype=float);out=[]
            for k in range(len(source)-1):
                a,b=source[k:k+2];p0=source[max(k-1,0)];p3=source[min(k+2,len(source)-1)]
                mid=.5*(a+b)+.0625*(a+b-p0-p3)
                mid[3:]=np.maximum(.001,mid[3:])
                out.extend((a.tolist(),mid.tolist()))
            out.append(source[-1].tolist());profile=out;sides=max(8,round(sides*.78))
        sides=max(5,round(sides*(.50 if self.lod else 1)))
        centers=[vec(*a[:3]) for a in profile]
        points=[]; colours=[]; uvs=[]; faces=[]
        for k,(p,row) in enumerate(zip(centers,profile)):
            t=unit(centers[min(k+1,len(centers)-1)]-centers[max(k-1,0)])
            ref=vec(1,0,0) if abs(t[0])<.94 else vec(0,1,0)
            u=unit(ref-t*np.dot(t,ref));v=unit(np.cross(t,u))
            f=k/(len(profile)-1)
            for j in range(sides):
                a=math.tau*j/sides
                normal=unit(u*math.cos(a)/max(row[3],.001)+v*math.sin(a)/max(row[4],.001))
                radial=1.0
                if self.surface and material=='cloth':
                    # Low-amplitude asymmetric drape flutes, tapered at garment ends.
                    radial+=.045*math.sin(a*6+.7*f)*math.sin(math.pi*f)+.018*math.sin(a*11-2*f)*math.sin(math.pi*f)
                position=p+u*(row[3]*math.cos(a)*radial)+v*(row[4]*math.sin(a)*radial)
                if deform is not None:position=vec(*deform(position,a,f))
                # Subtle anisotropic colour granularity, deterministic and continuous.
                fleck=1+.025*math.sin(position[0]*61+position[2]*29+position[1]*11)+.018*math.cos(position[1]*74-position[2]*23)
                if self.surface and material in ('fur','hair','feather'):
                    fleck*=1+.016*math.sin(a*7+f*19)+.012*math.cos(a*11-f*23)
                if self.surface and material=='cloth':fleck*=1+.06*math.cos(a*6+.7*f)*math.sin(math.pi*f)
                points.append(position)
                colours.append(tuple(max(0,min(1,c*fleck)) for c in colour(position,normal,f)))
                uvs.append([position[0]*2+position[2]*2.8,position[1]*2.4+position[2]*.64])
        for k in range(len(profile)-1):
            for j in range(sides):
                a=k*sides+j;b=k*sides+(j+1)%sides;c=a+sides;d=b+sides
                faces.extend([(a,b,c),(b,d,c)])
        for k in range(1,sides-1):
            faces.extend([(0,k+1,k),((len(profile)-1)*sides,(len(profile)-1)*sides+k,(len(profile)-1)*sides+k+1)])
        normals=np.zeros((len(points),3))
        for a,b,c in faces:
            n=np.cross(points[b]-points[a],points[c]-points[a])
            for i in (a,b,c):normals[i]+=n
        start=len(self.mesh.p)
        for p,n,uv,col in zip(points,normals,uvs,colours):self.mesh.vert(p,unit(n),uv,col)
        if self.surface:
            # UV seam duplicates keep the last quad inside its tile. Shared
            # geometric normals on both seam copies prevent a visible seam.
            seam={}
            for k in range(len(profile)):
                for j in range(sides):
                    i=k*sides+j
                    self.mesh.uv[start+i]=list(surface_uv(material,j/sides,k/(len(profile)-1)))
                i=k*sides
                seam[i]=len(self.mesh.p)-start
                self.mesh.vert(points[i],unit(normals[i]),surface_uv(material,1,k/(len(profile)-1)),colours[i])
            for a,b,c in faces:
                ids=(a,b,c)
                if len({i//sides for i in ids})>1 and any(i%sides==sides-1 for i in ids) and any(i%sides==0 for i in ids):
                    ids=tuple(seam.get(i,i) for i in ids)
                self.mesh.tri(*(start+i for i in ids))
        else:
            for a,b,c in faces:self.mesh.tri(start+a,start+b,start+c)
        self.surfaces.append({'start':start,'end':len(self.mesh.p),'material':material,'join':join})
    def ellipsoid(self,c,r,colour,sides=12,surface=None,join=True):
        x,y,z=c;rx,ry,rz=r
        profile=[]
        for angle in [-math.pi/2+.025,-math.pi/3,-math.pi/6,0,math.pi/6,math.pi/3,math.pi/2-.025]:
            profile.append((x,y,z+rz*math.sin(angle),rx*math.cos(angle),ry*math.cos(angle)))
        self.loft(profile,colour,sides,surface,join)
    def limb(self,key,profile,colour,foot='paw'):
        self.loft(profile,colour,12 if self.surface else 10)
        for i,n in enumerate(['root','upper','joint','lower','ankle','contact']):
            self.anchor(key+'.'+n,profile[round(i*(len(profile)-1)/5)][:3])
        x,y,z,r,_=profile[-1]
        if foot=='hoof':
            # Two anatomical cloven lobes with subtly separated toes.
            for s in [-1,1]:
                self.ellipsoid((x+r*.44*s,.042,z+.026),(r*.53,.042,r*1.13),solid(DARK),8)
        else:
            self.ellipsoid((x,.035,z+.027),(r*1.28,.035,r*1.8),colour,10)
            for s in [-1,0,1]:
                self.ellipsoid((x+s*r*.63,.019,z+.075),(r*.40,.019,r*.65),colour,6)
    def eyes(self,x,y,z,size,colour=EYE):
        if self.natural_eyes:x-=size*.14
        for s in [-1,1]:
            # Small, dark laterally-set eyes with iris highlights and fur ridge.
            self.ellipsoid((s*x,y,z),(size*(.43 if self.natural_eyes else .55),size,size*1.16),solid(colour),12)
            self.ellipsoid((s*(x+size*(.32 if self.natural_eyes else .42)),y+.004,z+.004),(size*.24,size*.65,size*.62),solid((.012,.010,.009)),8)
            self.ellipsoid((s*(x+size*(.48 if self.natural_eyes else .59)),y+size*.26,z+size*.20),(size*.085,size*.12,size*.13),solid((.63,.66,.61)),6)
    def muzzle(self,c,r):
        self.ellipsoid(c,r,solid(NOSE),12);self.anchor('nose',c)
    def ear(self,key,profile,outer,inside=(.58,.34,.27)):
        def paint(p,n,f):
            return blend(outer,inside,max(0,n[2])*.8) if f<.92 else blend(outer,DARK,.25)
        self.loft(profile,paint,12 if self.surface else 10,join=False);self.anchor(key+'.base',profile[0][:3]);self.anchor(key+'.tip',profile[-1][:3])
    def antler(self,rows):
        self.loft([(*p,r,r) for p,r in rows],palette((.67,.58,.42),HORN,(.40,.31,.22)),8,'horn' if self.surface else None)

def deer(lod,stag,surface=None):
    a=Animal(lod,surface,natural_eyes=bool(surface));coat=DEER if stag else DOE
    def body_colour(p,n,f):
        c=coat(p,n,f)
        c=blend(c,CREAM,max(0,min(1,(p[2]-.57)/.38))*(.25+.4*max(0,-n[1])))
        return blend(c,(.18,.12,.08),max(0,min(1,(.25-p[1])/.25))*.72)
    a.anatomy_colour=body_colour
    # A long back, warmer flanks, tucked belly and rounded rump.
    a.loft([(0,.85,-.68,.025,.055),(0,.88,-.56,.205,.245),(0,.91,-.36,.245,.29),(0,.91,-.10,.221,.27),(0,.94,.19,.226,.285),(0,.97,.37,.21,.29),(0,.98,.52,.14,.215),(0,.99,.58,.037,.09)],coat,18)
    # Neck arcs forward, narrows into the skull. Stag has a fuller throat.
    a.loft([(0,.95,.26,.075,.09),(0,1.04,.40,.156,.18),(0,1.08,.43,.167 if stag else .138,.195),(0,1.25,.52,.115 if stag else .094,.135),(0,1.39,.58,.084,.099),(0,1.45,.61,.065,.075)],coat,16)
    a.anchor('spine',(0,.96,0));a.anchor('neck',(0,1.08,.43));a.anchor('head',(0,1.43,.61))
    def face(p,n,f):return blend(coat(p,n,f),CREAM,max(0,-n[1])*.65+max(0,f-.50)*.5)
    a.loft([(0,1.42,.48,.024,.05),(0,1.43,.58,.105,.126),(0,1.43,.69,.113,.105),(0,1.40,.81,.080,.075),(0,1.38,.91,.056,.05),(0,1.38,.96,.047,.032)],face,16)
    a.muzzle((0,1.38,.958),(.052,.032,.026));a.eyes(.098,1.46,.716,.025)
    for s,k in [(-1,'L'),(1,'R')]:
        a.ear('ear.'+k,[(s*.075,1.47,.55,.034,.021),(s*.145,1.54,.52,.052,.020),(s*.215,1.61,.49,.035,.015),(s*.25,1.64,.46,.004,.004)],(.42,.25,.13),(.62,.49,.38))
        def legcoat(p,n,f):return blend(coat(p,n,f),(.18,.12,.08),max(0,(.24-p[1])/.24)*.72)
        a.limb('front.'+k,[(s*.095,.96,.34,.055,.055),(s*.135,.83,.35,.103,.105),(s*.16,.74,.36,.09,.085),(s*.17,.51,.36,.043,.045),(s*.17,.30,.37,.026,.031),(s*.17,.12,.37,.026,.027),(s*.17,.065,.39,.042,.032)],legcoat,'hoof')
        a.limb('hind.'+k,[(s*.088,.91,-.43,.055,.07),(s*.13,.79,-.42,.133,.14),(s*.18,.68,-.39,.112,.122),(s*.18,.48,-.28,.061,.06),(s*.18,.30,-.49,.039,.043),(s*.18,.16,-.48,.024,.027),(s*.18,.065,-.43,.041,.034)],legcoat,'hoof')
        if stag:
            a.antler([((s*.052,1.51,.59),.033),((s*.070,1.63,.58),.029),((s*.13,1.75,.51),.023),((s*.19,1.86,.42),.018),((s*.235,1.99,.37),.012),((s*.26,2.08,.40),.003)])
            for b in [[((s*.087,1.67,.55),.022),((s*.12,1.73,.70),.015),((s*.14,1.84,.76),.003)],[((s*.15,1.79,.48),.018),((s*.24,1.87,.57),.012),((s*.28,1.96,.58),.003)],[((s*.21,1.93,.39),.014),((s*.33,2.00,.33),.009),((s*.35,2.08,.34),.003)]]:
                a.antler(b)
    a.loft([(0,.98,-.59,.072,.050),(0,.91,-.72,.078,.045),(0,.82,-.78,.052,.032),(0,.76,-.80,.007,.008)],palette((.33,.19,.09),(.50,.34,.16),(.85,.76,.52)),12,join=False)
    a.anchor('tail',(0,.98,-.59));return a

def canid(lod,wolf,surface=None):
    a=Animal(lod,surface,natural_eyes=bool(surface))
    if wolf:
        coat=WOLF;S=1.0;chest=.60;top=.83;body=.61;tailbase=.66;headY=.86;headZ=.67
    else:
        coat=FOX;S=.68;chest=.57;top=.77;body=.60;tailbase=.62;headY=.80;headZ=.66
    def q(row):return tuple(v*S for v in row)
    def loft(rows,c,s=14):a.loft([q(row) for row in rows],c,s)
    def mark(p,n,f):
        c=coat(p,n,f)
        if wolf:return blend(c,(.10,.105,.097),max(0,n[1])*.40)
        return blend(c,(.91,.83,.67),max(0,-n[1])*.68)
    def body_colour(p,n,f):
        c=mark(p,n,f)
        c=blend(c,(.10,.10,.085) if wolf else (.052,.039,.027),max(0,min(1,(.52*S-p[1])/(.32*S)))*.84)
        c=blend(c,CREAM,max(0,min(1,(p[2]-.55*S)/(.48*S)))*max(0,-n[1])*.6)
        return blend(c,(.10,.10,.08) if wolf else (.88,.82,.66),max(0,min(1,(-p[2]/S-1.15)/.4)))
    a.anatomy_colour=body_colour
    loft([(0,.63,-.69,.035,.05),(0,.66,-.55,.18,.19),(0,.68,-.32,.19,.172),(0,.67,-.08,.17,.15),(0,.68,.18,.21,.22),(0,.70,.40,.22,.24),(0,.71,.52,.13,.17),(0,.72,.58,.036,.06)],mark,18)
    loft([(0,.69,.28,.09,.10),(0,.73,.40,.17,.19),(0,.79,.45,.17,.19),(0,.85,.57,.14,.15),(0,.87,.64,.095,.105)],mark,16)
    a.anchor('spine',q((0,.7,0)));a.anchor('neck',q((0,.79,.45)));a.anchor('head',q((0,.86,.65)))
    def headpaint(p,n,f):
        return blend(coat(p,n,f),(.78,.75,.66) if wolf else (.87,.78,.59),max(0,-n[1])*.85)
    loft([(0,.87,.48,.056,.06),(0,.89,.57,.13,.125),(0,.88,.69,.143,.118),(0,.85,.79,.105,.085),(0,.82,.88,.077,.054),(0,.81,.99,.059,.045),(0,.81,1.035,.046,.034)],headpaint,16)
    a.muzzle(q((0,.81,1.042)),q((.055,.038,.032)));a.eyes(.122*S,.918*S,.745*S,.025*S,(.34,.23,.077) if wolf else (.20,.12,.033))
    for s,k in [(-1,'L'),(1,'R')]:
        eh=1.12 if wolf else 1.20
        a.ear('ear.'+k,[q(row) for row in [(s*.075,.94,.58,.047,.036),(s*.11,1.02,.57,.070,.036),(s*.14,eh-.04,.55,.035,.017),(s*.16,eh,.53,.004,.004)]],(.22,.21,.17) if wolf else (.28,.10,.035),(.51,.40,.32))
        def lc(p,n,f):return blend(coat(p,n,f),(.10,.10,.085) if wolf else (.052,.039,.027),max(0,min(1,(.56*S-p[1])/(.29*S)))*.96)
        for name,rows in [('front',[(s*.075,.73,.36,.044,.05),(s*.13,.62,.40,.105,.111),(s*.17,.50,.43,.076,.08),(s*.17,.35,.42,.052,.06),(s*.17,.17,.44,.029,.038),(s*.17,.036,.465,.043,.040)]),('hind',[(s*.076,.70,-.43,.05,.05),(s*.13,.59,-.42,.116,.12),(s*.18,.49,-.33,.092,.09),(s*.18,.30,-.53,.048,.06),(s*.18,.14,-.48,.030,.034),(s*.18,.036,-.42,.043,.04)])]:
            # Foot proportions are authored separately to keep all toes grounded.
            a.loft([q(row) for row in rows],lc,10)
            for i,part in enumerate(['root','upper','joint','lower','contact']):a.anchor(name+'.'+k+'.'+part,q(rows[round(i*(len(rows)-1)/4)][:3]))
            x,y,z,r,_=q(rows[-1])
            a.ellipsoid((x,.035*S,z+.035*S),(r*1.26,.035*S,r*1.8),lc,12)
            for u in [-1,0,1]:a.ellipsoid((x+u*r*.60,.020*S,z+.076*S),(r*.39,.020*S,r*.66),lc,6)
    def tailcolour(p,n,f):
        return blend(coat(p,n,f),(.10,.10,.08) if wolf else (.88,.82,.66),max(0,(f-.56)/.31))
    tail=[(0,.67,-.58,.070,.070),(0,.58,-.81,.117,.117),(0,.49,-1.04,.133,.123),(0,.39,-1.28,.101,.104),(0,.34,-1.45,.066,.060),(0,.36,-1.56,.006,.008)] if wolf else [(0,.67,-.58,.076,.081),(0,.60,-.80,.145,.165),(0,.54,-1.05,.195,.203),(0,.50,-1.30,.163,.159),(0,.48,-1.54,.093,.088),(0,.52,-1.68,.007,.009)]
    loft(tail,tailcolour,16);a.anchor('tail',q(tail[0][:3]));return a

def boar(lod,surface=None):
    a=Animal(lod,surface,natural_eyes=bool(surface))
    def body_colour(p,n,f):
        c=BOAR(p,n,f);return blend(c,(.08,.06,.045),max(0,min(1,(.25-p[1])/.25))*.50)
    a.anatomy_colour=body_colour
    a.loft([(0,.53,-.73,.045,.08),(0,.57,-.56,.25,.27),(0,.60,-.27,.286,.31),(0,.64,.07,.29,.326),(0,.69,.34,.265,.30),(0,.67,.56,.175,.22),(0,.62,.64,.05,.08)],BOAR,20)
    def mane(p,n,f):return blend(BOAR(p,n,f),(.052,.046,.037),max(0,n[1])*.85)
    a.loft([(0,.82,-.48,.04,.027),(0,.90,-.15,.11,.08),(0,.94,.17,.13,.09),(0,.94,.39,.087,.066),(0,.84,.56,.014,.02)],mane,12,surface="hair" if surface else None,join=False)
    a.loft([(0,.66,.38,.11,.14),(0,.65,.53,.22,.22),(0,.59,.73,.182,.171),(0,.50,.90,.114,.103),(0,.46,1.06,.093,.078)],BOAR,18)
    a.muzzle((0,.458,1.075),(.107,.075,.045))
    for s in [-1,1]:a.ellipsoid((s*.047,.475,1.113),(.022,.018,.006),solid((.013,.01,.009)),8)
    a.eyes(.185,.667,.730,.021)
    a.anchor('spine',(0,.65,0));a.anchor('neck',(0,.65,.53));a.anchor('head',(0,.59,.73))
    for s,k in [(-1,'L'),(1,'R')]:
        a.ear('ear.'+k,[(s*.115,.76,.52,.055,.045),(s*.16,.90,.49,.085,.044),(s*.20,.99,.46,.046,.023),(s*.235,1.03,.44,.004,.004)],(.18,.13,.10),(.38,.21,.17))
        for name,rows in [('front',[(s*.108,.64,.35,.055,.06),(s*.155,.52,.35,.103,.107),(s*.19,.43,.36,.087,.082),(s*.19,.23,.38,.049,.052),(s*.19,.065,.39,.056,.045)]),('hind',[(s*.10,.62,-.47,.06,.06),(s*.16,.49,-.46,.115,.12),(s*.20,.39,-.43,.083,.083),(s*.20,.20,-.50,.049,.052),(s*.20,.065,-.47,.054,.044)])]:
            a.limb(name+'.'+k,rows,BOAR,'hoof')
        a.antler([((s*.09,.42,.96),.024),((s*.135,.44,1.01),.024),((s*.16,.51,1.04),.018),((s*.16,.58,1.03),.004)])
    a.loft([(0,.64,-.64,.023,.023),(0,.57,-.78,.018,.019),(0,.47,-.82,.017,.017),(0,.46,-.91,.008,.009)],BOAR,8,join=False);a.anchor('tail',(0,.64,-.64));return a

def hare(lod,rabbit=False,surface=None):
    a=Animal(lod,surface,natural_eyes=bool(surface));coat=palette((.25,.24,.19),(.41,.37,.29),(.76,.70,.57)) if rabbit else HARE
    a.anatomy_colour=coat
    a.loft([(0,.22,-.30,.025,.044),(0,.25,-.23,.15,.17),(0,.27,-.10,.158,.20),(0,.25,.055,.123,.147),(0,.27,.17,.094,.118),(0,.29,.21,.035,.052)],coat,18)
    a.loft([(0,.28,.12,.08,.085),(0,.36,.18,.085,.093),(0,.40,.24,.078,.081)],coat,12)
    a.loft([(0,.39,.16,.037,.047),(0,.41,.23,.087,.084),(0,.40,.30,.082,.069),(0,.365,.37,.044,.041),(0,.35,.405,.030,.027)],coat,16)
    a.muzzle((0,.35,.408),(.029,.019,.014));a.eyes(.072,.429,.292,.020 if surface else .025 if rabbit else .024)
    a.anchor('spine',(0,.27,0));a.anchor('neck',(0,.35,.18));a.anchor('head',(0,.41,.23))
    for s,k in [(-1,'L'),(1,'R')]:
        ear=[(s*.039,.45,.23,.026,.017),(s*.059,.51,.21,.039,.022),(s*.074,.57,.18,.041,.020),(s*.078,.61,.16,.026,.014),(s*.081,.62,.157,.005,.005)] if rabbit else [(s*.039,.45,.23,.026,.017),(s*.059,.53,.197,.036,.022),(s*.077,.65,.145,.032,.017),(s*.092,.74,.113,.020,.009),(s*.097,.774,.108,.004,.003)]
        a.ear('ear.'+k,ear,(.33,.29,.22) if rabbit else (.40,.29,.17),(.65,.43,.36))
        a.ellipsoid((s*.073,.18,-.16),(.105,.128,.140),coat,12) if surface else a.ellipsoid((s*.10,.18,-.16),(.092,.15,.15),coat,12)
        for n,rows in [('front',[(s*.071,.29,.145,.035,.045),(s*.080,.16,.17,.027,.027),(s*.080,.070,.185,.021,.026),(s*.080,.035,.24,.026,.029)]),('hind',[(s*.105,.29,-.16,.081,.10),(s*.13,.15,-.085,.052,.057),(s*.13,.075,-.16,.036,.039),(s*.13,.035,-.09,.039,.041)])]:
            if surface:
                # Keep the thigh and the shoulder rooted inside the torso.
                x,y,z,r,d=rows[0];rows[0]=(x*.62,y,z,r*.70,d*.70)
                if n=='hind':
                    x,y,z,r,d=rows[1];rows[1]=(x*.90,y,z,r*1.15,d*1.12)
            a.loft(rows,coat if surface else HARE,12 if surface else 10);a.anchor(n+'.'+k+'.root',rows[0][:3]);a.anchor(n+'.'+k+'.joint',rows[1][:3]);a.anchor(n+'.'+k+'.contact',rows[-1][:3])
            x,y,z,r,_=rows[-1];a.ellipsoid((x,.025,z+.044),(r,.025,.095 if n=='hind' else .055),coat,10)
    a.ellipsoid((0,.26,-.305),(.055,.059,.068),palette((.40,.32,.23),(.66,.58,.43),(.81,.75,.62)),12);a.anchor('tail',(0,.26,-.275));return a

def badger(lod,surface=None):
    a=Animal(lod,surface,natural_eyes=bool(surface))
    a.loft([(0,.25,-.46,.03,.045),(0,.275,-.35,.145,.18),(0,.285,-.17,.186,.204),(0,.29,.08,.183,.18),(0,.285,.25,.159,.147),(0,.27,.36,.089,.102)],BADGER,18)
    def stripes(p,n,f):
        x,y,z=p
        # Cream head with two diagonal charcoal stripes, carried across eyes.
        side=abs(x);stripe=side>.032 and side<.125 and y>.266 and y<.357+.45*(z-.40)
        if not surface:return (.064,.066,.064) if stripe else (.81,.80,.71)
        # Soft stripe edges stay visible on the continuous remeshed head.
        band=max(0,min(1,(side-.028)/.018,(.135-side)/.020,(y-.245)/.030,(.375+.45*(z-.40)-y)/.030))
        return blend((.83,.81,.73),(.052,.053,.05),band)
    def body_colour(p,n,f):
        fade=max(0,min(1,(p[2]-.255)/.12))
        c=blend(BADGER(p,n,f),stripes(p,n,f),fade)
        return blend(c,(.09,.088,.08),max(0,min(1,(.21-p[1])/.10))*.95)
    a.anatomy_colour=body_colour
    a.loft([(0,.27,.26,.10,.12),(0,.29,.35,.131,.12),(0,.285,.45,.102,.097),(0,.26,.55,.07,.065),(0,.235,.64,.047,.045)],stripes,22)
    a.muzzle((0,.234,.65),(.05,.036,.023));a.eyes(.097,.319,.473,.016)
    a.anchor('spine',(0,.29,0));a.anchor('neck',(0,.27,.26));a.anchor('head',(0,.29,.35))
    for s,k in [(-1,'L'),(1,'R')]:
        a.ear('ear.'+k,[(s*.096,.35,.34,.035,.022),(s*.116,.40,.33,.039,.027),(s*.122,.436,.33,.024,.016),(s*.121,.448,.33,.006,.007)],(.18,.18,.16),(.61,.59,.51))
        for name,zz in [('front',.22),('hind',-.30)]:
            a.limb(name+'.'+k,[(s*.075,.285,zz,.04,.04),(s*.113,.215,zz,.070,.074),(s*.13,.14,zz+.015,.06,.064),(s*.14,.065,zz+.035,.047,.049)],(lambda p,n,f:(.09,.088,.08)) if surface else solid((.09,.088,.08)),'paw')
    a.loft([(0,.30,-.39,.071,.063),(0,.24,-.51,.057,.061),(0,.21,-.63,.013,.014)],BADGER,12);a.anchor('tail',(0,.29,-.39));return a

BUILDERS={'red-deer-stag':lambda l,surface=None:deer(l,True,surface),'red-deer-doe':lambda l,surface=None:deer(l,False,surface),'red-fox':lambda l,surface=None:canid(l,False,surface),'grey-wolf':lambda l,surface=None:canid(l,True,surface),'wild-boar':boar,'brown-hare':lambda l,surface=None:hare(l,False,surface),'european-rabbit':lambda l,surface=None:hare(l,True,surface),'badger':badger}
