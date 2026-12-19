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
  assert len(arm.animation_data.nla_tracks)==len(v['clips'])
  for track in arm.animation_data.nla_tracks:assert len(track.strips)==1
  print('NATIVE IMPORT PASS',lod['path'],flush=True)
 # LOD0 remains loaded after reverse order
 b=v['bounds'];center=Vector((0,-(b['min'][2]+b['max'][2])/2,v['height']*.52))
 span=max(v['height']*1.3,(b['max'][2]-b['min'][2])*1.36)
 scene,cam=studio(center,span,(2.4,-2.6,.70),(360,300))
 scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.render.fps=24
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
 # Each actual model is loaded once. Select one NLA track at a time.
 for clip in v['clips']:
  for tr in arm.animation_data.nla_tracks:tr.mute=tr.name!=clip
  tr=next(tr for tr in arm.animation_data.nla_tracks if tr.name==clip)
  strip=tr.strips[0];duration=m['clips'][clip]['seconds']
  count=16 # evenly sampled frames, independent of clip duration
  target=OUT/'previews'/f'{k}-{clip}'
  target.mkdir(parents=True,exist_ok=True)
  for i in range(count):
   frame=strip.frame_start+(strip.frame_end-strip.frame_start)*i/count
   scene.frame_set(int(frame),subframe=frame-int(frame))
   scene.render.filepath=str(target/f'{i:02}.png');bpy.ops.render.render(write_still=True)
  print('RENDERED',k,clip,flush=True)
