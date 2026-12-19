"""Render actual field-model thumbnails and a true-scale farm scene overview."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'art/agriculture';P=A/'previews';M=json.loads((A/'manifest.json').read_text());ARCH=json.loads((ROOT/'art/architecture/manifest.json').read_text())
def setup(target,eye,span,w,h,name):
 bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.018));ground=bpy.context.object
 material=bpy.data.materials.new('Meadow ground');material.diffuse_color=(.23,.29,.14,1);ground.data.materials.append(material)
 bpy.ops.object.camera_add(location=eye);cam=bpy.context.object;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span
 s=bpy.context.scene;s.camera=cam;world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.76,.83,.69,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.62
 bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.43,-.56,-.36);light.data.energy=2.2;light.data.angle=.12
 s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=str(P/f'{name}.jpg');bpy.ops.render.render(write_still=True)
def import_model(spec):
 bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['model']['path']))
 objs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(objs)==1
 o=objs[0];assert len(o.data.polygons)==spec['model']['triangles'];assert all(s.material for s in o.material_slots);return o
for key,spec in M['assets'].items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 o=import_model(spec);print('VERIFIED',key,len(o.data.polygons),flush=True)
 setup((0,0,.40),(3,-5,3.7),3.70,650,540,key)
bpy.ops.wm.read_factory_settings(use_empty=True)
for t in ARCH['farmScene']:
 o=import_model(ARCH['buildings'][t['asset']]);o.location=(t['x'],-t['z'],0);o.rotation_euler.z=t['yaw']
# Duplicates share one mesh per tile type in Blender, like instancing in browser.
for parcel in M['parcels']:
 k=M['crops'][parcel['crop']]['variants'][parcel['state']];first=import_model(M['assets'][k]);n=0
 for row in range(parcel['rows']):
  for col in range(parcel['columns']):
   o=first if n==0 else first.copy()
   if n:o.data=first.data;bpy.context.collection.objects.link(o)
   n+=1;u=(col-(parcel['columns']-1)/2)*M['cellMeters'];v=(row-(parcel['rows']-1)/2)*M['cellMeters'];a=parcel['yaw']
   o.location=(parcel['x']+math.cos(a)*u+math.sin(a)*v,-parcel['z']+math.sin(a)*u-math.cos(a)*v,.012)
   o.rotation_euler.z=a+(math.pi if (row+col)%2 else 0)
# Landscape framing includes all fields and the distinct buildings, not a live WebGL screenshot.
setup((0,-5,0),(30,-88,74),108,1600,1000,'farm-overview')
