"""Reusable Y-up metre-scale architectural mesh parts; shared GLB exporter."""
from collections import defaultdict
import math, random
import numpy as np
from asset_geometry import Mesh,unit,vec

MATERIALS={'timber':1.6,'plaster':2.0,'thatch':1.15,'shingle':1.5,'masonry':1.8,'planks':1.7}
BAY=2.; WALL_H=2.62
class Part:
 def __init__(self):self.meshes=defaultdict(Mesh)
 def face(self,mat,points,uv=None,tint=(1,1,1),normal=None):
  p=[np.asarray(q,dtype=float) for q in points];n=unit(np.cross(p[1]-p[0],p[2]-p[0])) if normal is None else unit(normal)
  if uv is None:
   axis=int(np.argmax(abs(n)));a,b=[i for i in range(3) if i!=axis];k=MATERIALS[mat];uv=[[float(q[a]/k),float(q[b]/k)] for q in p]
  m=self.meshes[mat];ids=[m.vert(q,n,t,list(tint)) for q,t in zip(p,uv)]
  for i in range(1,len(ids)-1):m.tri(ids[0],ids[i],ids[i+1])
 def box(self,mat,center,size,tint=(1,1,1),yaw=0):
  x,y,z=[v*.5 for v in size];p=[vec(-x,-y,-z),vec(x,-y,-z),vec(x,y,-z),vec(-x,y,-z),vec(-x,-y,z),vec(x,-y,z),vec(x,y,z),vec(-x,y,z)]
  cen=np.array(center);c,s=math.cos(yaw),math.sin(yaw)
  # texture projected using local coordinates, not global assembly orientation
  for face in [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4)]:
   q=[p[i] for i in face];n=unit(np.cross(q[1]-q[0],q[2]-q[0]));axes=[j for j in range(3) if j!=int(np.argmax(abs(n)))];uv=[[v[axes[0]]/MATERIALS[mat],v[axes[1]]/MATERIALS[mat]] for v in q]
   self.face(mat,[cen+vec(c*v[0]+s*v[2],v[1],-s*v[0]+c*v[2]) for v in q],uv,tint)
 def beam(self,a,b,w=.15,d=None,tint=(.94,.91,.85),mat='timber'):
  a=np.array(a,dtype=float);b=np.array(b,dtype=float);t=unit(b-a);d=w if d is None else d
  ref=vec(0,0,1) if abs(t[2])<.91 else vec(1,0,0);u=unit(np.cross(ref,t));v=unit(np.cross(t,u));r=.19
  ring=[(-.5+r,-.5),(.5-r,-.5),(.5,-.5+r),(.5,.5-r),(.5-r,.5),(-.5+r,.5),(-.5,.5-r),(-.5,-.5+r)]
  p=[a+u*x*w+v*y*d for x,y in ring];q=[b+u*x*w+v*y*d for x,y in ring];length=float(np.linalg.norm(b-a));tile=MATERIALS[mat]
  for j in range(8):
   k=(j+1)%8;shade=.94+.06*((j+3)%3)/2
   self.face(mat,[p[j],p[k],q[k],q[j]],[[j/8,0],[(j+1)/8,0],[(j+1)/8,length/tile],[j/8,length/tile]],[a*shade for a in tint])
  self.face(mat,list(reversed(p)),tint=tint);self.face(mat,q,tint=tint)
 def add(self,other,pos=(0,0,0),yaw=0):
  c,s=math.cos(yaw),math.sin(yaw);o=np.array(pos)
  def rot(p):return vec(c*p[0]+s*p[2],p[1],-s*p[0]+c*p[2])
  for mat,src in other.meshes.items():
   dst=self.meshes[mat];off=len(dst.p)
   for p,n,uv,col in zip(src.p,src.n,src.uv,src.c):dst.vert(rot(p)+o,rot(n),uv,col)
   dst.i.extend(i+off for i in src.i)
  return self

def rect(p,mat,x0,x1,y0,y1,z=0,depth=.18,tint=(1,1,1)):
 if x1-x0>.001 and y1-y0>.001:p.box(mat,((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,depth),tint)

def wall(kind='solid',fill='plaster',frame_only=False):
 p=Part();h=WALL_H
 # Continuous wall pieces around actual voids, not overlay textures.
 if kind=='doorway':x0,x1,y0,y1=-.53,.53,0,2.14
 elif kind=='window':x0,x1,y0,y1=-.46,.46,.94,1.92
 elif kind=='open':x0,x1,y0,y1=-.84,.84,0,2.38
 else:x0=x1=0;y0=y1=0
 if not frame_only:
  if kind=='solid':rect(p,fill,-1,1,0,h,tint=(.96,.96,.91))
  else:
   rect(p,fill,-1,x0,0,h);rect(p,fill,x1,1,0,h);rect(p,fill,x0,x1,0,y0);rect(p,fill,x0,x1,y1,h)
 # Bevel-cut structural timbers with real opening framing.
 for z in [-.105,.105]:
  for x in [-.92,.92]:p.beam((x,.02,z),(x,h,z),.155,.135)
  p.beam((-1,h-.07,z),(1,h-.07,z),.17,.145)
  if kind not in ('doorway','open'):p.beam((-1,.08,z),(1,.08,z),.16,.145)
  if kind=='solid':
   p.beam((-1,1.18,z),(1,1.18,z),.13,.135)
   p.beam((-.83,.16,z),(.78,1.11,z),.13,.13)
   p.beam((-.81,1.29,z),(.80,h-.18,z),.115,.12)
  else:
   for x in (x0-.045,x1+.045):p.beam((x,y0,z),(x,y1+.05,z),.11,.125)
   p.beam((x0-.12,y1+.02,z),(x1+.12,y1+.02,z),.145,.15)
   if y0>0:p.beam((x0-.12,y0-.015,z),(x1+.12,y0-.015,z),.12,.15)
  if kind=='window':
   p.beam((0,y0,z+.025),(0,y1,z+.025),.055,.07)
   p.beam((x0,(y0+y1)/2,z+.025),(x1,(y0+y1)/2,z+.025),.05,.07)
 if kind=='window' and not frame_only:
  p.add(shutter(),(-.70,.95,.25),-.13);p.add(shutter(),(.70,.95,.25),.13)
  p.box('timber',(0,.91,.24),(1.18,.13,.37))
 return p

def door(width=1.03,height=2.09):
 p=Part();n=max(4,round(width/.20))
 for j in range(n):
  x=-width/2+width*(j+.5)/n;p.box('planks',(x,height/2,0),(width/n-.012,height,.09),(.80+.045*(j%3),.78+.04*(j%3),.68+.04*(j%3)))
 for y in [.27,height-.27]:p.beam((-width*.49,y,.07),(width*.49,y,.07),.14,.06)
 p.beam((-width*.39,.34,.07),(width*.39,height-.34,.07),.105,.06)
 p.box('timber',(width*.34,1.02,.13),(.10,.07,.12),(.30,.31,.29))
 return p

def shutter():
 p=Part()
 for j in range(3):p.box('planks',(-.19+j*.19,.48,0),(.18,.96,.07),(.82,.89,.82))
 for y in [.16,.78]:p.beam((-.30,y,.05),(.30,y,.05),.105,.055)
 return p

def foundation(length=2,depth=.48,height=.42):
 p=Part();p.box('masonry',(0,-height/2,0),(length,height,depth),(.91,.93,.89))
 p.box('masonry',(0,-.035,0),(length+.035,.07,depth+.08),(.99,.99,.95))
 return p

def floor(width=2,depth=2):
 p=Part();p.box('planks',(0,-.07,0),(width,.14,depth),(.86,.86,.79));return p

def roof_half(kind='thatch',run=2.65,rise=1.8,length=2,side=1):
 # Origin: eave baseline at x=0. Ridge is at x=side*run, y=rise.
 # Continuous opaque substrate and extra irregular edge geometry.
 p=Part();th=.20 if kind=='thatch' else .11;count=max(5,round(length*5));rng=random.Random(319+round(run*100)+int(kind=='shingle'))
 zs=[-length/2+i*length/count for i in range(count+1)]
 eaves=[0]+[rng.uniform(-.12,.10) if kind=='thatch' else rng.uniform(-.045,.045) for _ in range(count-1)]+[0]
 def point(f,z,dy=0):return vec(side*run*f,rise*f+dy,z)
 def face(points,uv,tint):
  if side==-1:points=list(reversed(points));uv=list(reversed(uv))
  p.face(kind,points,uv,tint)
 for i in range(count):
  z0,z1=zs[i:i+2];e0,e1=eaves[i:i+2]
  # A softly bowed profile with continuous texture and uneven overhang.
  a=point(0,z0,e0);b=point(0,z1,e1);c=point(.52,z1,.06);d=point(.52,z0,.06)
  uv=[[z0/MATERIALS[kind],0],[z1/MATERIALS[kind],0],[z1/MATERIALS[kind],-math.hypot(run,rise)*.52/MATERIALS[kind]],[z0/MATERIALS[kind],-math.hypot(run,rise)*.52/MATERIALS[kind]]]
  tint=(1,.97,.89) if kind=='thatch' else (.92,.94,.96)
  face([a,b,c,d],uv,tint)
  e=point(1,z1);f=point(1,z0);face([d,c,e,f],[uv[3],uv[2],[z1/MATERIALS[kind],-math.hypot(run,rise)/MATERIALS[kind]],[z0/MATERIALS[kind],-math.hypot(run,rise)/MATERIALS[kind]]],tint)
  p.face(kind,[b,a,a-vec(0,th,0),b-vec(0,th,0)],tint=(.75,.71,.63))
 # Eave fascia & rafters on the underside, end cuts close roof cross section.
 p.beam((0,-th,-length/2),(0,-th,length/2),.13,.105)
 for z in [-length/2,length/2]:
  p.beam((0,-th,z),(side*run,rise-th,z),.13,.15)
  p.face(kind,[point(0,z),point(.52,z,.06),point(1,z),point(1,z)-vec(0,th,0),point(.52,z,.06)-vec(0,th,0),point(0,z)-vec(0,th,0)],tint=(.81,.78,.70))
 p.face(kind,[point(0,-length/2,-th),point(1,-length/2,-th),point(1,length/2,-th),point(0,length/2,-th)],tint=(.62,.58,.49))
 return p

def gable(width=4,rise=1.8,fill='plaster',edge=0):
 p=Part();w=width/2;h=rise
 for z in [-.09,.09]:
  pts=[vec(-w,0,z),vec(w,0,z)]+([vec(w,edge,z)] if edge>0 else [])+[vec(0,h,z)]+([vec(-w,edge,z)] if edge>0 else [])
  p.face(fill,pts if z>0 else pts[::-1],tint=(.93,.92,.86))
  p.beam((-w,0,z),(w,0,z),.14,.14);p.beam((-w,edge,z),(0,h,z),.145,.14);p.beam((0,h,z),(w,edge,z),.145,.14)
  p.beam((0,0,z),(0,h,z),.14,.14)
  for x in (-w*.48,w*.48):p.beam((x,0,z),(0,h*.73,z),.11,.125)
 return p

def chimney(height=3.2):
 p=Part();w=.67
 # Hollow stack, raised coping cap with visible flue opening.
 for x in [-w/2+.105,w/2-.105]:p.box('masonry',(x,height/2,0),(.21,height,w))
 for z in [-w/2+.105,w/2-.105]:p.box('masonry',(0,height/2,z),(w-.42,height,.21))
 for x in [-.31,.31]:p.box('masonry',(x,height-.04,0),(.24,.22,.85),(.92,.90,.85))
 for z in [-.31,.31]:p.box('masonry',(0,height-.04,z),(.38,.22,.24),(.92,.90,.85))
 return p

def fireplace():
 p=Part();p.box('masonry',(0,.13,0),(1.65,.26,1.04))
 for x in [-.61,.61]:p.box('masonry',(x,.67,-.02),(.38,1.1,.68))
 p.box('masonry',(0,.69,-.32),(.85,1.10,.17),(.61,.59,.54))
 p.box('masonry',(0,1.30,-.02),(1.65,.23,.78))
 p.box('masonry',(0,1.55,-.08),(1.24,.35,.63))
 p.box('masonry',(0,1.79,-.11),(.79,.26,.57))
 p.beam((-.85,1.42,.41),(.85,1.42,.41),.105,.16)
 return p

def fence(gate=False):
 p=Part()
 for x in [-.92,.92]:
  p.beam((x,-.10,0),(x,1.17,0),.17,.18)
  p.box('timber',(x,1.17,0),(.19,.075,.20),(.85,.83,.77))
 for y in [.35,.82]:p.beam((-.88,y,0),(.88,y+.045,0),.115,.11)
 if gate:
  for j in range(7):p.beam((-.72+j*.24,.16,.04),(-.72+j*.24,1.01+(j%2)*.035,.04),.10,.07,mat='planks')
  p.beam((-.76,.21,.10),(.76,.95,.10),.11,.075)
 return p

def bench():
 p=Part()
 p.box('planks',(0,.90,0),(1.87,.14,.65))
 for x in [-.73,.73]:
  for z in [-.23,.23]:p.beam((x,0,z),(x,.87,z),.12,.12)
  p.beam((x,.27,-.25),(x,.27,.25),.11,.1)
 p.beam((-.78,.37,0),(.78,.37,0),.11,.12)
 return p

def well():
 p=Part();n=12
 # Custom wedge stones have real mortar seams and never intersect adjacent stones.
 MATERIALS['well-water']=1.0
 def wedge(a,b,ri,ro,y0,y1,tint):
  def point(r,q,y):return (r*math.cos(q),y,r*math.sin(q))
  v=[point(r,q,y) for y in (y0,y1) for r,q in ((ri,a),(ro,a),(ro,b),(ri,b))]
  for ids,shade in [((4,5,6,7),1),((0,3,2,1),.72),((0,1,5,4),.88),((1,2,6,5),1),((2,3,7,6),.88),((3,0,4,7),.62)]:
   p.face('masonry',[v[i] for i in ids],tint=tuple(c*shade for c in tint))
 # Continuous dark mortar backing occupies the middle of the stone thickness.
 # The backing never shares coplanar surfaces with the dressed stones.
 for j in range(n):
  a=j*math.tau/n;b=(j+1)*math.tau/n
  wedge(a+.0002,b-.0002,.665,.865,.015,.76,(.55,.56,.53))
 for row in range(3):
  for j in range(n):
   a=(j+.5*(row%2))*math.tau/n;b=a+math.tau/n
   wedge(a+.012,b-.012,.625,.905,.025+row*.25,.258+row*.25,(.84+.04*(j%3),.89,.83))
 for j in range(n):
  a=j*math.tau/n;b=a+math.tau/n
  wedge(a+.009,b-.009,.59,.94,.77,.89,(.99,.96,.91))
 # Solid recessed basin and water surface: no view through to terrain.
 # Water is an opaque textured art surface, avoiding reflections/render passes.
 for j in range(n):
  a=j*math.tau/n;b=(j+1)*math.tau/n
  def pt(r,q,y):return (r*math.cos(q),y,r*math.sin(q))
  p.face('masonry',[(0,.036,0),pt(.69,b,.036),pt(.69,a,.036)],tint=(.38,.44,.40))
  p.face('well-water',[(0,.16,0),pt(.64,b,.16),pt(.64,a,.16)],tint=(.92,1,.99),normal=(0,1,0))
 for x in [-.72,.72]:p.beam((x,0,0),(x,2.58,0),.18,.19)
 p.beam((-.90,1.80,0),(.90,1.80,0),.13,.13)
 p.beam((-.14,1.8,0),(.14,1.8,0),.22,.22)
 p.beam((0,1.8,0),(0,1.15,0),.035,.035,tint=(.77,.67,.47))
 p.box('planks',(0,1.05,0),(.27,.25,.27))
 for s in [-1,1]:p.add(roof_half('shingle',1.07,.64,1.73,-s),(s*1.07,2.5,0))
 p.beam((0,3.14,-.91),(0,3.14,.91),.15,.15)
 return p
