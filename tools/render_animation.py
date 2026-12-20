"""Import each actual skinned GLB in Blender; render sampled loops.
Frames are converted to compact WebP by the separate preview packer.
"""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,studio,ROOT
from mathutils import Vector
import bpy
OUT=ROOT/'art/animation';m=json.loads((OUT/'manifest.json').read_text())
selected=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
for k,v in m['assets'].items():
 if selected and k not in selected:continue
 for lod in reversed(v['lods']):
  setup();bpy.ops.import_scene.gltf(filepath=str(ROOT/lod['path']))
  arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
  mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and any(mod.type=='ARMATURE' for mod in o.modifiers))
  assert len(arm.data.bones)==lod['jointCount'] and len(mesh.data.polygons)==lod['triangles']
  if v.get('tool'):
   tool=bpy.data.objects[v['tool']]
   assert len(tool.data.polygons)==v['toolTriangles'] and tool.parent is not None
  assert len(arm.animation_data.nla_tracks)==len(v['clips'])
  for track in arm.animation_data.nla_tracks:assert len(track.strips)==1
  print('NATIVE IMPORT PASS',lod['path'],flush=True)
 # LOD0 remains loaded after reverse order
 b=v['bounds'];center=Vector((0,-(b['min'][2]+b['max'][2])/2,v['height']*.52))
 span=max(v['height']*1.3,(b['max'][2]-b['min'][2])*1.36)
 if 'wave' in v['clips']:
  center.z+=.09
  span*=1.1
 scene,cam=studio(center,span,(2.4,-2.6,.70),(360,300))
 if v.get('tool'):
  # Look over the sleeve toward the work point. +X is up in the grip frame.
  from mathutils import Matrix
  side=-1 if v['side']=='right' else 1
  eye=Vector((.44,.60,side*.30))
  focus=Vector((.21,.0,-side*.11))
  front=(eye-focus).normalized()
  right=Vector((1,0,0)).cross(front).normalized()
  up=front.cross(right)
  cam.rotation_euler=Matrix((right,up,front)).transposed().to_euler()
  cam.location=eye
  cam.data.type='PERSP'
  cam.data.lens={'stone-axe':17.8,'hammer':22,'unlit-torch':16.5}[v['tool']]
  bpy.ops.object.light_add(type='AREA',location=(.8,.6,side*.3))
  fill=bpy.context.object
  fill.rotation_euler=(-fill.location).to_track_quat('-Z','Y').to_euler()
  fill.data.energy=12
  fill.data.size=1.4
  ground=next(o for o in scene.objects if o.name=='Plane')
  ground.rotation_euler=cam.rotation_euler
  ground.location=-front*.65
 scene.cycles.samples=6;scene.cycles.use_denoising=False;scene.render.fps=m['fps']
 arm.animation_data.action=None
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
 # Each actual model is loaded once. Select one NLA track at a time.
 for clip in v['clips']:
  for tr in arm.animation_data.nla_tracks:tr.mute=tr.name!=clip
  tr=next(tr for tr in arm.animation_data.nla_tracks if tr.name==clip)
  strip=tr.strips[0];duration=m['clips'][clip]['seconds']
  count=m["previewFrames"] # evenly sampled frames, independent of clip duration
  target=OUT/'previews'/f'{k}-{clip}'
  target.mkdir(parents=True,exist_ok=True)
  for i in range(count):
   if '--sample' in selected and i not in (0,8,13,18):continue
   frame=strip.frame_start+(strip.frame_end-strip.frame_start)*i/count
   scene.frame_set(int(frame),subframe=frame-int(frame))
   if v.get('tool'):
    from bpy_extras.object_utils import world_to_camera_view
    projected=[world_to_camera_view(scene,cam,tool.matrix_world @ vert.co) for vert in tool.data.vertices]
    assert all(.002<=p.x<=.998 and .002<=p.y<=.998 for p in projected), (k,clip,i,'tool outside camera')
   scene.render.filepath=str(target/f'{i:02}.png');bpy.ops.render.render(write_still=True)
  print('RENDERED',k,clip,flush=True)
