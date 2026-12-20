"""Opt-in continuous-body topology stage for original static animal models.
Only authored fur volumes marked joinable are fused. Eyes, horns, ears,
hooves and other small detail retain their independent canonical geometry.
"""
import json,subprocess,tempfile
from pathlib import Path
import numpy as np
from asset_geometry import Mesh,unit
from surface_atlas import uv
BLENDER=Path(__file__).with_name('remesh_anatomy_blender.py')
def fuse_body(a,settings,lod):
    old=a.mesh
    joined=[p for p in a.surfaces if p['material']==a.surface and p['join']]
    assert len(joined)>=3 and a.anatomy_colour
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
        tex=uv(a.surface,mirrored((q[2]+.30*q[0])*2.2),mirrored(q[1]*2.2))
        colour=a.anatomy_colour(point,n,0)
        result.vert(point,n,tex,tuple(float(np.clip(c,0,1)) for c in colour))
    for face in fused['faces']:result.tri(*face)
    count=len(result.p);triangles=len(result.i)//3
    # Preserve all detail primitives byte-for-byte except their relocated indices.
    ids=sorted(set(i for f in other for i in f));remap={i:count+j for j,i in enumerate(ids)}
    for i in ids:result.vert(np.array(old.p[i]),np.array(old.n[i]),old.uv[i],old.c[i])
    for f in other:result.tri(*(remap[i] for i in f))
    a.mesh=result
    return {'bodyVertices':count,'bodyTriangles':triangles,'sourceVolumes':len(joined),'method':'voxel-union-decimate'}
