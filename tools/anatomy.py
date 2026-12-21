"""Opt-in continuous-body topology stage for original static animal models.
Only authored fur volumes marked joinable are fused. Eyes, horns, ears,
hooves and other small detail retain their independent canonical geometry.
"""
import json,subprocess,tempfile,math
from pathlib import Path
import numpy as np
from asset_geometry import Mesh,unit
from surface_atlas import uv
BLENDER=Path(__file__).with_name('remesh_anatomy_blender.py')
def _remesh(old,joined,surface,colour_fn,settings,lod):
    assert len(joined)>=3 and colour_fn
    selected=set(i for q in joined for i in range(q['start'],q['end']))
    indices=sorted(selected);mapping={i:j for j,i in enumerate(indices)}
    faces=[old.i[i:i+3] for i in range(0,len(old.i),3)]
    body=[f for f in faces if f[0] in selected]
    other=[f for f in faces if f[0] not in selected]
    assert all(all(i in selected for i in f) for f in body)
    assert all(all(i not in selected for i in f) for f in other)
    job={'vertices':[old.p[i] for i in indices],'faces':[[mapping[i] for i in f] for f in body],
         'voxel':settings['voxel'][lod],'target':settings['triangles'][lod],'smooth':settings.get('smooth',3)}
    with tempfile.TemporaryDirectory(prefix='itav-anatomy-') as d:
        src=Path(d)/'input.json';dst=Path(d)/'output.json';src.write_text(json.dumps(job))
        run=subprocess.run(['blender','-b','-t','4','--python-exit-code','1','-P',str(BLENDER),'--',str(src),str(dst)],capture_output=True,text=True)
        if run.returncode or not dst.exists():raise RuntimeError(run.stdout+run.stderr)
        fused=json.loads(dst.read_text())
    result=Mesh();points=np.array(fused['vertices']);lo=points.min(axis=0);span=np.maximum(points.max(axis=0)-lo,.001)
    # Continuous model-space mapping avoids old UV seams at shoulders/hips.
    for point,norm in zip(points,fused['normals']):
        n=unit(norm);q=(point-lo)/span
        # Mirrored repeat keeps the fur/skin scale more uniform over long torsos.
        def mirrored(x):return abs((x%2)-1)
        tex=uv(surface,mirrored((q[2]+.30*q[0])*2.2),mirrored(q[1]*2.2))
        colour=colour_fn(point,n,0)
        if settings.get('coatDetail'):
            # Model-space grizzling follows the coat rather than repeating
            # across separate limb UVs; restrained contrast preserves markings.
            x,y,z=point
            noise=1+.040*math.sin(78*x+29*y+46*z)+.025*math.cos(44*y-63*z+15*x)+.018*math.sin(112*z+33*x)
            colour=tuple(c*noise for c in colour)
        result.vert(point,n,tex,tuple(float(np.clip(c,0,1)) for c in colour))
    for face in fused['faces']:result.tri(*face)
    count=len(result.p);triangles=len(result.i)//3
    stats={'bodyVertices':count,'bodyTriangles':triangles,'sourceVolumes':len(joined),'method':'voxel-union-decimate'}
    return result, selected, stats

def _append(result,old,faces):
    count=len(result.p)
    # Preserve all detail primitives byte-for-byte except their relocated indices.
    ids=sorted(set(i for f in faces for i in f));remap={i:count+j for j,i in enumerate(ids)}
    for i in ids:result.vert(np.array(old.p[i]),np.array(old.n[i]),old.uv[i],old.c[i])
    for f in faces:result.tri(*(remap[i] for i in f))
def fuse_body(a,settings,lod):
    old=a.mesh
    joined=[p for p in a.surfaces if p['material']==a.surface and p['join']]
    result,selected,stats=_remesh(old,joined,a.surface,a.anatomy_colour,settings,lod)
    faces=[old.i[i:i+3] for i in range(0,len(old.i),3) if old.i[i] not in selected]
    _append(result,old,faces)
    a.mesh=result
    return stats

def fuse_regions(a,settings,lod):
    # Multiple disjoint anatomical/garment shells in the single existing GLB.
    # All selectors refer to the original authored geometry, not shifted indices.
    old=a.mesh;result=Mesh();used=set();metadata={}
    for name,region in a.anatomy_regions.items():
        spec=settings[region['kind']]
        try:shell,selected,stats=_remesh(old,region['parts'],region['material'],region['colour'],spec,lod)
        except RuntimeError as exc:raise RuntimeError(f'{name} LOD {lod}: {exc}') from exc
        assert not used.intersection(selected),name
        used.update(selected)
        stats.update(vertexStart=len(result.p),triangleStart=len(result.i)//3)
        _append(result,shell,[shell.i[i:i+3] for i in range(0,len(shell.i),3)])
        metadata[name]=stats
    _append(result,old,[old.i[i:i+3] for i in range(0,len(old.i),3) if old.i[i] not in used])
    a.mesh=result
    return metadata
