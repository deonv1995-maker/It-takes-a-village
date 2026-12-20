"""Native Blender decimation, preserving each mesh's texture coordinates."""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
src,dst,target=sys.argv[sys.argv.index('--')+1:];target=int(target);parts=json.loads(Path(src).read_text())
total=sum(len(p['f']) for p in parts);out=[]
for p in parts:
 me=bpy.data.meshes.new(p['name']);me.from_pydata(p['p'],[],p['f']);me.update()
 uv=me.uv_layers.new();color=me.color_attributes.new(name='tint',type='FLOAT_COLOR',domain='POINT')
 for v,c in zip(color.data,p['c']):v.color=(*c,1)
 for loop in me.loops:uv.data[loop.index].uv=p['uv'][loop.vertex_index]
 ob=bpy.data.objects.new(p['name'],me);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob
 # Eyes and buckle stay exact; other meshes are apportioned the global budget.
 ratio=min(1,target/total)
 if len(p['f'])>200 and not p.get('preserve_topology',False):
  d=ob.modifiers.new('LOD','DECIMATE');d.ratio=ratio;d.use_collapse_triangulate=True
  bpy.ops.object.modifier_apply(modifier=d.name)
 me=ob.data;me.calc_loop_triangles()
 uv=me.uv_layers.active;co=me.color_attributes['tint'];result={'p':[],'n':[],'uv':[],'c':[],'f':[]};lookup={}
 for tri in me.loop_triangles:
  face=[]
  for li in tri.loops:
   vi=me.loops[li].vertex_index;q=uv.data[li].uv;key=(vi,round(q.x,7),round(q.y,7))
   if key not in lookup:
    lookup[key]=len(result['p']);v=me.vertices[vi];n=v.normal
    if n.length<.9:n=tri.normal
    result['p'].append(list(v.co));result['n'].append(list(n));result['uv'].append(list(q));result['c'].append(list(co.data[vi].color)[:3])
   face.append(lookup[key])
  if len(set(face))==3:result['f'].append(face)
 if p.get('preserve_topology',False):
  assert len(result['f'])==len(p['f']), f"Protected shell lost triangles: {p['name']}"
  result['protected_triangles']=len(result['f'])
 out.append(result)
Path(dst).write_text(json.dumps(out,separators=(',',':')))
