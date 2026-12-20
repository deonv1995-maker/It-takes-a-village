import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,import_model,studio,render,ROOT
from mathutils import Vector
OUT=ROOT/'art/character-pilot'
m=json.loads((OUT/'manifest.json').read_text())
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
assert requested<=set(m['assets']),'Unknown character ID'
for k,v in m['assets'].items():
 if requested and k not in requested:continue
 setup();import_model(v,1);setup();import_model(v)
 center=Vector((0,0,v['height']*.50));s,cam=studio(center,v['height']*1.15,(1.5,-3.2,.12),(640,820));s.cycles.samples=24;s.cycles.use_denoising=False;render(s,k,OUT)
 eye=center+Vector((0,-3.2,.1))*v['height'];cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();render(s,k+'-front',OUT)
 eye=center+Vector((3.2,-.15,.1))*v['height'];cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();render(s,k+'-profile',OUT)
 x,y,z=v['anchors']['head'];center=Vector((x,-z,y));cam.data.ortho_scale=.42;eye=center+Vector((.40,-3,.1))*.42;cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=700;s.render.resolution_y=620;render(s,k+'-face',OUT)
