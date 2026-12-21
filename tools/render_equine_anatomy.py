"""Render silhouette and native scale comparison using the actual game assets."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import render_pack, ROOT,setup,import_model,studio,render
from mathutils import Vector
import bpy
out=ROOT/'art/equine-anatomy'
render_pack(out,['anatomical-horse'],{'anatomical-horse'})
spec=json.loads((out/'manifest.json').read_text())['assets']['anatomical-horse']
setup();horse=import_model(spec)
# Clay view intentionally strips texture: shape is the approval gate.
clay=bpy.data.materials.new('Clay anatomy');clay.diffuse_color=(.50,.46,.41,1)
horse.data.materials.clear();horse.data.materials.append(clay)
b=spec['bounds'];center=Vector((0,-(b['min'][2]+b['max'][2])/2,spec['height']*.48))
span=max((b['max'][2]-b['min'][2])*1.26,spec['height']*1.52)
s,_=studio(center,span,(2.6,-.06,.52));render(s,'clay-profile',out)
if '--' in sys.argv:
    dist=Path(sys.argv[sys.argv.index('--')+1]);setup()
    horse=import_model(spec);horse.location.x=.52
    bpy.ops.import_scene.gltf(filepath=str(dist/'character-individuality/models/woodcutter-lod0.glb'))
    rigs=[o for o in bpy.context.selected_objects if o.type=='ARMATURE']
    for obj in rigs or [o for o in bpy.context.selected_objects if o.parent is None]:obj.location.x=-1.12
    s,cam=studio(Vector((-.16,-.14,1.00)),4.1,(2.4,-3.1,.76),(1000,700));render(s,'npc-comparison',out)
