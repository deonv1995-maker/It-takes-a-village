"""Render actual GLBs for the mobile asset studio. Run: blender -b -t 4 --python tools/render_trees.py"""
import bpy,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'art/trees'; P=OUT/'previews'; P.mkdir(exist_ok=True)
manifest=json.loads((OUT/'manifest.json').read_text())
def setup():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 w=bpy.data.worlds.new('Soft studio sky');s.world=w;w.use_nodes=True
 w.node_tree.nodes.get('Background').inputs[0].default_value=(.66,.77,.7,1)
 w.node_tree.nodes.get('Background').inputs[1].default_value=.65
 bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.11))
 plane=bpy.context.object
 ground=bpy.data.materials.new('Meadow neutral');ground.diffuse_color=(.30,.39,.24,1);plane.data.materials.append(ground)
 bpy.ops.object.light_add(type='AREA',location=(-14,-12,22));key=bpy.context.object;key.data.energy=2800;key.data.shape='DISK';key.data.size=11
 key.rotation_euler=(Vector((0,0,6))-key.location).to_track_quat('-Z','Y').to_euler()
 bpy.ops.object.light_add(type='SUN',location=(8,-8,20));sun=bpy.context.object;sun.rotation_euler=(.35,-.5,-.5);sun.data.energy=2.2;sun.data.angle=.13
 s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.use_denoising=False
 s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.render.threads_mode='FIXED';s.render.threads=4
 return s
def import_model(name,lod):
 bpy.ops.import_scene.gltf(filepath=str(OUT/'models'/f'{name}-lod{lod}.glb'))
 objs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(objs)==1
 triangles=sum(len(o.data.polygons) for o in objs)
 assert triangles==manifest['trees'][name]['lods'][lod]['triangles']
 print('VERIFIED',name,lod,triangles,flush=True)
 return objs
def cam(s,eye,target,scale):
 bpy.ops.object.camera_add(location=eye);c=bpy.context.object;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=scale;s.camera=c
def render(s,path,w,h,fmt):
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.image_settings.file_format=fmt
 if fmt=='JPEG':s.render.image_settings.quality=88
 s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
for name,data in manifest['trees'].items():
 for lod in range(2):
  s=setup();import_model(name,lod);h=data['nominalHeight'];cam(s,(h*1.3,-h*2.8,h*.84),(0,0,h*.48),h*1.27)
  render(s,P/f'{name}-lod{lod}.jpg',640,750,'JPEG')
s=setup()
for i,name in enumerate(manifest['trees']):
 for o in import_model(name,0):o.location.x+=(i-1)*14
cam(s,(0,-60,18),(0,0,7.5),49);render(s,P/'lineup.png',1100,600,'PNG')
