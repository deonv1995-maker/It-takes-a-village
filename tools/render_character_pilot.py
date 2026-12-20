import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,import_model,studio,render,ROOT
from mathutils import Vector
OUT=ROOT/'art/character-pilot'
m=json.loads((OUT/'manifest.json').read_text())
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
crown_only='--crown-only' in requested;requested.discard('--crown-only')
low_only='--low-only' in requested;requested.discard('--low-only')
assert requested<=set(m['assets']),'Unknown character ID'
for k,v in m['assets'].items():
 if requested and k not in requested:continue
 # Render the exact GLB for each detail level from the reported high angle.
 for lod in (() if low_only else (0,1)):
  setup();import_model(v,lod);x,y,z=v['anchors']['head'];center=Vector((x,-z,y+.06));s,cam=studio(center,.38,(.7,-2,2),(640,640));s.cycles.samples=20;s.cycles.use_denoising=False;render(s,k+f'-crown-lod{lod}',OUT)
 # Full-body LOD1 render ensures the default image fallback is honest.
 setup();import_model(v,1);center=Vector((0,0,v['height']*.50));s,cam=studio(center,v['height']*1.15,(1.5,-3.2,.12),(640,820));s.cycles.samples=20;s.cycles.use_denoising=False;render(s,k+'-lod1',OUT)
 if crown_only or low_only:continue
 setup();import_model(v,1);setup();import_model(v)
 center=Vector((0,0,v['height']*.50));s,cam=studio(center,v['height']*1.15,(1.5,-3.2,.12),(640,820));s.cycles.samples=24;s.cycles.use_denoising=False;render(s,k,OUT)
 eye=center+Vector((0,-3.2,.1))*v['height'];cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();render(s,k+'-front',OUT)
 eye=center+Vector((3.2,-.15,.1))*v['height'];cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();render(s,k+'-profile',OUT)
 x,y,z=v['anchors']['head'];center=Vector((x,-z,y));cam.data.ortho_scale=.42;eye=center+Vector((.40,-3,.1))*.42;cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=700;s.render.resolution_y=620;render(s,k+'-face',OUT)
