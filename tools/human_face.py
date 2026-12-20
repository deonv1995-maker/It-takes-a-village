"""Continuous parametric facial surface and fitted scalp for static review NPCs.

Coordinates are normalized to stature. All relief is part of the same head mesh;
eyes and lip creases are deliberately separate fine detail, not anatomy volumes.
"""
import math
import numpy as np
from wildlife_geometry import blend

PROFILE=[(.811,.009,.019,.012),(.823,.034,.043,.007),(.840,.044,.051,.004),
         (.856,.046,.054,.002),(.875,.052,.056,0),(.894,.052,.054,-.002),
         (.912,.052,.055,-.003),(.934,.052,.056,-.006),(.951,.047,.05,-.009),
         (.968,.032,.036,-.009),(.980,.004,.007,-.009)]

def gauss(x,y,cx,cy,sx,sy):return math.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
def build_face(a,h,hs,hy,jaw,skin,hair,style,beard):
    # Broad skull shape, then continuous facial relief in the frontal hemisphere.
    def point(y,theta,offset=0):
        ys=[r[0] for r in PROFILE]
        rx,rz,cz=[float(np.interp(y,ys,[r[i] for r in PROFILE])) for i in (1,2,3)]
        rx*=1+(jaw-1)*max(0,min(1,(.88-y)/.045))
        x=rx*math.cos(theta);front=-math.sin(theta)
        z=cz+rz*front
        if front>0:
            g=lambda X,Y,sx,sy:gauss(abs(x),y,X,Y,sx,sy)
            # Nose bridge, tip, alae, orbital hollows, brow, cheeks and lips.
            relief=(.024*g(0,.878,.009,.008)+.015*g(0,.893,.0065,.021)
                    +.009*g(.009,.872,.006,.005)-.006*g(.023,.899,.014,.008)
                    +.0035*g(.024,.913,.019,.006)+.0035*g(.032,.880,.013,.012)
                    +.004*g(0,.851,.020,.006)+.003*g(0,.832,.021,.008))
            z+=relief*front**2
        x+=offset*math.cos(theta);z+=offset*front
        return (x*hs*h,hy(y)*h,z*hs*h)
    def unheight(v):return .825+(v/h-hy(.825))/hs
    def paint(p,n,f):
        x=abs(p[0]/(h*hs));y=unheight(p[1]);z=p[2]/(h*hs)
        c=skin
        if z>0:
            c=blend(c,(.60,.23,.16),.10*gauss(x,y,.032,.88,.02,.016)+.09*gauss(x,y,0,.877,.014,.014))
            c=blend(c,(.19,.09,.055),.16*gauss(x,y,.022,.899,.017,.009))
            c=blend(c,blend(skin,(.36,.10,.075),.62),.72*gauss(x,y,0,.849,.018,.0028))
            c=blend(c,blend(skin,(.14,.06,.04),.65),.75*gauss(x,y,.007,.871,.004,.0028))
            c=blend(c,(.91,.69,.51),.11*gauss(x,y,0,.888,.005,.017))
        if beard and z>-.004:
            line=.835+.017*min(1,x/.045)
            stubble=max(0,min(1,(line-y+.005)/.013))*(.72+.12*math.sin(x*470+y*320))
            c=blend(c,hair,stubble)
        return blend(c,(.95,.83,.71),.055*max(0,n[1]))
    paint.surface='skin'
    rings=32 if not a.lod else 22
    rows=[(0,hy(.811+(.980-.811)*i/(rings-1))*h,0,.04*h,.04*h) for i in range(rings)]
    a.loft(rows,paint,34,deform=lambda p,t,f:point(.811+(.980-.811)*f,t))
    if style not in ('bald','cap'):
        def scalp(p,t,f):
            front=-math.sin(t)
            line=.888+.045*max(0,front)**1.7-.012*max(0,-front)
            line+=.003*math.sin(3*t+.6)*max(0,front)
            y=line+(.980-line)*f
            # Intentional narrow raised locks along a continuous scalp.
            lift=(.0018+.0022*math.sin(math.pi*f)+.0010*math.cos(t*13+f*2))*min(1,f*15+.3)
            return point(y,t,lift)
        def paint_hair(p,n,f):
            return blend(hair,(.70,.47,.27),.055+max(0,n[1])*.10)
        paint_hair.surface='hair'
        a.loft([(0,hy(.888+.092*i/10)*h,0,.04*h,.04*h) for i in range(11)],paint_hair,32,deform=scalp)
