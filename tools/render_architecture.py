"""Render actual GLBs and verify model import, triangle counts and materials in Blender."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/architecture';P=OUT/'previews';P.mkdir(exist_ok=True);manifest=json.loads((OUT/'manifest.json').read_text())
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
for group in ('modules','buildings'):
 for key,spec in manifest[group].items():
  if requested and key not in requested:continue
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['model']['path']))
  objs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(objs)==1
  obj=objs[0];tris=sum(len(o.data.polygons) for o in objs);assert tris==spec['model']['triangles'];assert all(slot.material for slot in obj.material_slots)
  print('VERIFIED',key,tris,flush=True)
  bounds=[obj.matrix_world @ Vector(c) for c in obj.bound_box];lo=Vector([min(p[i] for p in bounds) for i in range(3)]);hi=Vector([max(p[i] for p in bounds) for i in range(3)])
  center=(lo+hi)*.5;span=max(hi.x-lo.x,hi.y-lo.y,hi.z-lo.z,.25);base=lo.z if key in ('timber-bridge','stone-bridge') else 0 if group=='buildings' or key=='well' else lo.z
  bpy.ops.mesh.primitive_plane_add(size=span*30,location=(0,0,base-.012));ground=bpy.context.object
  material=bpy.data.materials.new('Forest studio ground');material.diffuse_color=(.25,.29,.19,1);ground.data.materials.append(material)
  eye=center+Vector((span*1.65,-span*2.4,span*(1.22 if group=='buildings' else 1.5)))
  bpy.ops.object.camera_add(location=eye);cam=bpy.context.object;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span*(1.45 if group=='buildings' else 1.54)
  s=bpy.context.scene;s.camera=cam;world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.76,.83,.69,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.62
  bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.43,-.56,-.36);light.data.energy=2.2;light.data.angle=.12
  s.render.engine='CYCLES';s.cycles.samples=18 if group=='buildings' else 12;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=740 if group=='buildings' else 360;s.render.resolution_y=600 if group=='buildings' else 360;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91;s.render.filepath=str(P/f'{key}.jpg');bpy.ops.render.render(write_still=True)

  if spec.get('residential') and requested:
   eye=center+Vector((-span*1.5,span*2.5,span*1.25));cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(P/f'{key}-rear.jpg');bpy.ops.render.render(write_still=True)
