"""Native GLB contact review, with overview and palm closeups."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,studio,ROOT
from mathutils import Vector,Matrix
import bpy
OUT=ROOT/'art/character-pilot-grips'
m=json.loads((OUT/'manifest.json').read_text())
for key,v in m['assets'].items():
    setup()
    bpy.ops.import_scene.gltf(filepath=str(ROOT/v['lods'][0]['path']))
    arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and any(mod.type=='ARMATURE' for mod in o.modifiers)]
    assert sum(len(o.data.bones) for o in arms)==v['lods'][0]['jointCount']
    assert sum(len(o.data.polygons) for o in meshes)==v['lods'][0]['triangles']
    for obj in bpy.context.scene.objects:
        if obj.animation_data:
            obj.animation_data.action=None
            for tr in obj.animation_data.nla_tracks:tr.mute=False
    dual=len(v['hands'])==2
    focus=Vector((.15 if dual else .04,.04,.015))
    scene,cam=studio(focus,.72 if dual else .48,(0,.72,-.8),(720,540))
    bpy.data.objects.remove(bpy.data.objects['Plane'],do_unlink=True)
    forward=(cam.location-focus).normalized()
    right=Vector((1,0,0));right=(right-forward*right.dot(forward)).normalized();up=forward.cross(right)
    if up.dot(Vector((0,-1,0)))<0:right=-right;up=-up
    cam.rotation_euler=Matrix((right,up,forward)).transposed().to_euler()
    scene.cycles.samples=16
    scene.frame_set(1)
    scene.render.filepath=str(OUT/'previews'/f'{key}-overview.jpg');bpy.ops.render.render(write_still=True)
    for i,h in enumerate(v['hands']):
        center=Vector((h['center'][0],-h['center'][2],h['center'][1]))+Vector((h.get('offset',[0,0,0])[0],-h.get('offset',[0,0,0])[2],h.get('offset',[0,0,0])[1]))
        focus=center+Vector((0,.005,-.01));eye=focus+Vector((.12 if h['side']=='R' else -.12,.22,.65))
        cam.location=eye;cam.rotation_euler=(focus-eye).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.32
        scene.render.filepath=str(OUT/'previews'/f'{key}-{i}-contact.jpg');bpy.ops.render.render(write_still=True)
    print('NATIVE PASS',key,len(arms),flush=True)
