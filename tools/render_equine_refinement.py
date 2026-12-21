"""Matched portrait study of the refined horse and current NPC body."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import render_pack, ROOT,setup,import_model,studio,render
from mathutils import Vector
import bpy
out=ROOT/'art/equine-refinement'
render_pack(out,['chestnut-horse'],{'chestnut-horse'})
if '--' in sys.argv:
    dist=Path(sys.argv[sys.argv.index('--')+1])
    setup()
    spec=json.loads((out/'manifest.json').read_text())['assets']['chestnut-horse']
    horse=import_model(spec);horse.location.x=.55
    bpy.ops.import_scene.gltf(filepath=str(dist/'character-individuality/models/woodcutter-lod0.glb'))
    # imported rig uses current rest pose, not a separate substitute model
    rigs=[o for o in bpy.context.selected_objects if o.type=='ARMATURE']
    tops=[o for o in bpy.context.selected_objects if o.parent is None]
    for obj in (rigs or tops):obj.location.x=-1.10
    s,cam=studio(Vector((-.13,-.03,1)),3.9,(2.0,-3.4,.78),(1000,700))
    render(s,'npc-comparison',out)
