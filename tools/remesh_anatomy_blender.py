"""Blender subprocess: produce one closed, smoothed body from overlapping sculpt volumes.
Invoked by anatomy.py; inputs and outputs are local, temporary JSON only.
"""
import bpy,bmesh,json,sys
from pathlib import Path
src,dst=sys.argv[sys.argv.index('--')+1:]
job=json.loads(Path(src).read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
# Remesh in native game coordinates, independent of any GLB importer axis conversion.
mesh=bpy.data.meshes.new('authored-body');mesh.from_pydata(job['vertices'],[],job['faces']);mesh.update()
obj=bpy.data.objects.new('body',mesh);bpy.context.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
mesh.remesh_voxel_size=job['voxel'];mesh.remesh_voxel_adaptivity=0
mesh.use_remesh_preserve_volume=True
bpy.ops.object.voxel_remesh()
mesh=obj.data
# Gentle smoothing rounds the union's intersection creases, while preserving thin legs.
mod=obj.modifiers.new('soft anatomical joins','SMOOTH');mod.factor=.65;mod.iterations=job.get('smooth',3)
bpy.ops.object.modifier_apply(modifier=mod.name)
# Mesh is a closed surface. Decimation keeps the previous mobile triangle budget.
mesh=obj.data;mesh.calc_loop_triangles();count=len(mesh.loop_triangles)
if count>job['target']:
    dec=obj.modifiers.new('mobile topology','DECIMATE');dec.decimate_type='COLLAPSE';dec.ratio=job['target']/count;dec.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=dec.name)
mesh=obj.data
bm=bmesh.new();bm.from_mesh(mesh)
# Drop isolated remesh crumbs; conversely fail if a substantial limb disconnected.
seen=set();groups=[]
for v in bm.verts:
    if v in seen:continue
    stack=[v];seen.add(v);group=[]
    while stack:
        u=stack.pop();group.append(u)
        for e in u.link_edges:
            w=e.other_vert(u)
            if w not in seen:seen.add(w);stack.append(w)
    groups.append(group)
groups.sort(key=len,reverse=True)
assert groups and len(groups[0])>100
assert sum(map(len,groups[1:]))<=max(4,len(groups[0])*.008), [len(g) for g in groups]
for group in groups[1:]:bmesh.ops.delete(bm,geom=group,context='VERTS')
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges),'body must be watertight'
bm.to_mesh(mesh);bm.free();mesh.update()
mesh.calc_loop_triangles()
output={'vertices':[list(v.co) for v in mesh.vertices],'normals':[list(v.normal) for v in mesh.vertices],'faces':[list(f.vertices) for f in mesh.loop_triangles]}
Path(dst).write_text(json.dumps(output,separators=(',',':')))
