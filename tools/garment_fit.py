"""Clipped garment shells and fitted extensions, in anatomical source units."""
import numpy as np
import math

def clip_shell(points,faces,planes):
    """Clip triangles against affine half-spaces, welding generated boundaries."""
    verts=[];tri=[];index={}
    def vert(p):
        key=tuple(np.round(p,7))
        if key not in index:index[key]=len(verts);verts.append(np.asarray(p))
        return index[key]
    for face in faces:
        poly=[np.asarray(points[i]) for i in face]
        for axis,sign,limit in planes:
            if not poly:break
            dst=[];a=poly[-1];da=limit-sign*a[axis]
            for b in poly:
                db=limit-sign*b[axis]
                if (da>=0)!=(db>=0):dst.append(a+(b-a)*(da/(da-db)))
                if db>=0:dst.append(b)
                a,da=b,db
            poly=dst
        if len(poly)>=3:
            ix=[vert(p) for p in poly]
            for j in range(1,len(ix)-1):
                f=(ix[0],ix[j],ix[j+1])
                if len(set(f))==3:tri.append(f)
    return verts,tri

def waist_loop(verts,y):
    ids=[i for i,p in enumerate(verts) if abs(p[1]-y)<1e-6]
    if len(ids)<12:raise ValueError('No complete waist boundary')
    center=np.mean([verts[i] for i in ids],axis=0)
    return sorted(ids,key=lambda i:math.atan2(verts[i][0]-center[0],verts[i][2]-center[2])),center

def extend_tunic(verts,faces,waist,hem):
    """Extend actual clipped torso boundary, sharing its vertices. Bottom hangs down."""
    ids,center=waist_loop(verts,waist);base=list(ids);n=len(ids)
    for row in range(1,7):
        t=row/6;next_ids=[]
        for j,i in enumerate(base):
            p=np.array(verts[i]);delta=p-center;ang=math.atan2(delta[0],delta[2]);factor=1+.53*t+.035*t*math.sin(7*ang+1.2*t)
            q=center+delta*factor;q[1]=waist+(hem-waist)*t+.035*t*math.sin(5*ang)
            next_ids.append(len(verts));verts.append(q)
        for j in range(n):
            k=(j+1)%n;a,b=ids[j],ids[k];c,d=next_ids[j],next_ids[k]
            # Ordering at +Z advances +X, with the lower row below: outward +Z.
            faces.extend(((a,c,b),(b,c,d)))
        ids=next_ids
    return base,center,ids

def belt_mesh(verts,ids,center,waist):
    v=[];f=[];n=len(ids)
    for dy in (-.13,.11):
        for j in ids:
            q=np.array(verts[j]);q=center+(q-center)*1.085;q[1]=waist+dy;v.append(q)
    for j in range(n):
        k=(j+1)%n;f.extend(((j,k,n+j),(k,n+k,n+j)))
    return v,f
