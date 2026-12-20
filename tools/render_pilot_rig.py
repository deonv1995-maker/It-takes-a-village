"""Render sampled motion from the actual skinned pilot GLBs at each LOD."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,studio,ROOT
from mathutils import Vector
import bpy
OUT=ROOT/'art/character-pilot-rig'
m=json.loads((OUT/'manifest.json').read_text())
for key,v in m['assets'].items():
 for i,lod in enumerate(v['lods']):
  setup();bpy.ops.import_scene.gltf(filepath=str(ROOT/lod['path']))
  arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
  mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and any(mod.type=='ARMATURE' for mod in o.modifiers))
  assert len(arm.data.bones)==lod['jointCount'] and len(mesh.data.polygons)==lod['triangles']
  assert len(arm.animation_data.nla_tracks)==len(v['clips'])
  center=Vector((0,0,v['height']*.51))
  scene,cam=studio(center,v['height']*1.26,(1.7,-3.2,.20),(360,300))
  scene.cycles.samples=6;scene.cycles.use_denoising=False;scene.render.fps=m['fps']
  scene.render.image_settings.file_format='PNG';arm.animation_data.action=None
  for clip in v['clips']:
   for tr in arm.animation_data.nla_tracks:tr.mute=tr.name!=clip
   strip=next(tr.strips[0] for tr in arm.animation_data.nla_tracks if tr.name==clip)
   target=OUT/'frames'/f'{key}-lod{i}-{clip}';target.mkdir(parents=True,exist_ok=True)
   for j in range(m['previewFrames']):
    frame=strip.frame_start+(strip.frame_end-strip.frame_start)*j/m['previewFrames']
    scene.frame_set(int(frame),subframe=frame-int(frame))
    scene.render.filepath=str(target/f'{j:02}.png')
    bpy.ops.render.render(write_still=True)
   print('NATIVE RENDER PASS',key,i,clip,flush=True)
