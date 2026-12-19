"""Render the residential models at one scale using the canonical GLBs."""
import bpy,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'art/architecture/manifest.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
for key,x in [('cottage',-18),('family-house',-9),('farmhouse',4),('manor-house',19)]:
 bpy.ops.import_scene.gltf(filepath=str(ROOT/manifest['buildings'][key]['model']['path']))
 for obj in bpy.context.selected_objects:
  if obj.type=='MESH':obj.location.x+=x
bpy.ops.mesh.primitive_plane_add(size=500,location=(0,0,-.012))
material=bpy.data.materials.new('Forest studio ground');material.diffuse_color=(.25,.29,.19,1);bpy.context.object.data.materials.append(material)
eye=Vector((5,-52,24));center=Vector((0,0,3.4));bpy.ops.object.camera_add(location=eye)
cam=bpy.context.object;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=53
s=bpy.context.scene;s.camera=cam;world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.76,.83,.69,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.62
bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.43,-.56,-.36);light.data.energy=2.2;light.data.angle=.12
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=1600;s.render.resolution_y=650;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91;s.render.filepath=str(ROOT/'art/architecture/previews/residential-lineup.jpg');bpy.ops.render.render(write_still=True)
