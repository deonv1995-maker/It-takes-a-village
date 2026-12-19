"""Render actual standalone GLBs and an inspection cutaway of each furnished room."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/props';M=json.loads((OUT/'manifest.json').read_text());A=json.loads((ROOT/'art/architecture/manifest.json').read_text())
def load(spec):
 bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['model']['path']))
 o=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(o)==1;o=o[0];assert len(o.data.polygons)==spec['model']['triangles'];assert all(s.material for s in o.material_slots);return o
def render(name,target,span,eye,res=(560,460)):
 bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.012));ground=bpy.context.object
 mat=bpy.data.materials.new('Studio');mat.diffuse_color=(.25,.29,.19,1);ground.data.materials.append(mat)
 target=Vector(target);bpy.ops.object.camera_add(location=Vector(eye));cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span
 s=bpy.context.scene;s.camera=cam;world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.78,.85,.74,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.85
 bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.40,-.53,-.36);light.data.energy=2.6;light.data.angle=.20
 s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=res[0];s.render.resolution_y=res[1];s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=str(OUT/'previews'/f'{name}.jpg');bpy.ops.render.render(write_still=True)
for key,spec in M['assets'].items():
 bpy.ops.wm.read_factory_settings(use_empty=True);o=load(spec);bounds=[o.matrix_world@Vector(c) for c in o.bound_box];lo=Vector([min(v[i] for v in bounds) for i in range(3)]);hi=Vector([max(v[i] for v in bounds) for i in range(3)]);target=(lo+hi)*.5;span=max(hi-lo);print('VERIFIED',key,spec['model']['triangles'],flush=True)
 render(key,target,span*1.63,target+Vector((span*1.6,-span*2.7,span*1.60)))
lookup={t['id']:t for t in M['scene']}
def root(item):
 while item.get('parent'):item=lookup[item['parent']]
 return item['id']
for houseid in ['cottage','family']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 t=lookup[houseid];spec=A['buildings'][t['asset']];o=load(spec)
 # Strip roofing and upper wall segments for an illustrative inspection render.
 bm=bmesh.new();bm.from_mesh(o.data);remove=[]
 for f in bm.faces:
  mat=o.material_slots[f.material_index].material.name.lower()
  Y=[(o.matrix_world@v.co).z for v in f.verts]
  # hide roofing and faces above chest height; retain floor, hearth and lower walls
  if 'thatch' in mat or 'shingle' in mat or max(Y)>1.48:remove.append(f)
 bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(o.data);bm.free()
 c,s=math.cos(t['yaw']),math.sin(t['yaw'])
 for item in M['scene']:
  if item['id']==houseid or root(item)!=houseid:continue
  o=load(M['assets'][item['asset']]);dx,dz=item['x']-t['x'],item['z']-t['z'];u=dx*c-dz*s;v=dx*s+dz*c
  o.location=(u,-v,item['elevation']);o.rotation_mode='XYZ';o.rotation_euler.z=item['yaw']-t['yaw']
 span=max(spec['width'],spec['depth'])
 render(houseid+'-interior',(0,-.2,.70),span*1.49,(span*.45,-span*.78,span*1.12),(1024,800))
