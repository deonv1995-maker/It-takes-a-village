"""Native Blender renders of 11F.6 actual LOD0 files and validation of LOD1."""
import json,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from animal_preview import ROOT,setup,import_model,studio,render
OUT=ROOT/'art/animal-master'
assets=json.loads((OUT/'manifest.json').read_text())['assets']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for key,a in assets.items():
    if args and key not in args:continue
    setup();import_model(a,1);setup();import_model(a,0)
    b=a['bounds'];center=Vector(((b['min'][0]+b['max'][0])/2,-(b['min'][2]+b['max'][2])/2,a['height']*.49))
    span=max(a['depth']*1.36,a['height']*1.45)
    s,cam=studio(center,span,(2.1,-1.6,.76),(640,480))
    s.cycles.samples=8;s.cycles.use_denoising=False
    render(s,key,OUT)
    if key=='red-deer-doe':
        # Matched close-profile camera also used by the archived 11F.7 preview.
        setup();import_model(a,0)
        s,cam=studio(Vector((0,-.43,1.16)),.85,(3,-.05,.1),(700,700))
        render(s,key+'-face',OUT)
    print('RENDERED',key,flush=True)
