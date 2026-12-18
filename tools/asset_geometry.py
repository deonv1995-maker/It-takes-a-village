"""Shared deterministic game asset mesh geometry (Y-up, metres)."""
import math
import numpy as np

def unit(v):
 v=np.array(v,dtype=float); return v/max(1e-9,np.linalg.norm(v))
def vec(x,y,z): return np.array([x,y,z],dtype=float)
def val(rng,a,b):return rng.uniform(a,b)
def weighted(a,b,f):return a*(1-f)+b*f
class Mesh:
 def __init__(self): self.p=[];self.n=[];self.uv=[];self.c=[];self.i=[]
 def vert(self,p,n,uv,c):
  i=len(self.p);self.p.append(p.tolist());self.n.append(n.tolist());self.uv.append(uv);self.c.append(c);return i
 def tri(self,a,b,c):self.i.extend([a,b,c])
 def arrays(self):
  return (np.array(self.p,'<f4'),np.array(self.n,'<f4'),np.array(self.uv,'<f4'),np.array(self.c,'<f4'),np.array(self.i,'<u2'))
def tube(mesh, pts, radii, sides, rng, bark_kind):
 start=len(mesh.p); total=0
 # preserve a consistent angular phase along the tube
 phase=val(rng,0,math.tau)
 tile_u=max(1,round(2*math.pi*radii[0]/1.7))
 offset_v=val(rng,0,1)
 rough=[val(rng,.83,1.15) for j in range(sides)]
 for k,p in enumerate(pts):
  tangent=unit(pts[min(k+1,len(pts)-1)]-pts[max(0,k-1)])
  ref=vec(0,0,1) if abs(np.dot(tangent,vec(0,0,1)))<.9 else vec(1,0,0)
  u=unit(np.cross(tangent,ref));v=unit(np.cross(tangent,u))
  if k: total+=np.linalg.norm(pts[k]-pts[k-1])
  for j in range(sides+1):
   a=math.tau*j/sides+phase+k*.12
   n=math.cos(a)*u+math.sin(a)*v
   ridge=rough[j%sides]
   color=[.82+0.18*ridge]*3
   if k==0 and p[1]<.2 and bark_kind!='birch':color=[.8,.9,.65]
   mesh.vert(p+n*radii[k]*ridge,n,[j/sides*tile_u,offset_v+total*.68],color)
 for k in range(len(pts)-1):
  for j in range(sides):
   a=start+k*(sides+1)+j;b=a+1;c=a+sides+1;d=c+1
   mesh.tri(a,b,c);mesh.tri(b,d,c)
 # cap the end, with end normal
 t=unit(pts[-1]-pts[-2]);cap=mesh.vert(pts[-1],t,[.5,.5],[.80,.80,.80])
 for j in range(sides):mesh.tri(start+(len(pts)-1)*(sides+1)+j,start+(len(pts)-1)*(sides+1)+j+1,cap)
def card(mesh,center,size,normal,rng,tint,shape):
 n=unit(normal);axis=vec(0,1,0) if abs(n[1])<.9 else vec(0,0,1)
 u=unit(np.cross(axis,n));v=unit(np.cross(n,u))
 a=val(rng,-math.pi,math.pi)
 u,v=u*math.cos(a)+v*math.sin(a),-u*math.sin(a)+v*math.cos(a)
 w=size*.5;h=size*(.5 if shape!='pine' else .37)
 idx=len(mesh.p)
 for p,uv in [(-u*w-v*h,[0,1]),(u*w-v*h,[1,1]),(u*w+v*h,[1,0]),(-u*w+v*h,[0,0])]:mesh.vert(center+p,n,uv,tint)
 mesh.tri(idx,idx+1,idx+2);mesh.tri(idx,idx+2,idx+3)
