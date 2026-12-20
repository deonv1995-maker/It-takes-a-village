"""Render real camera-space carry and separate contact/whole-tool inspections."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,studio,ROOT
from mathutils import Vector,Matrix
import bpy
OUT=ROOT/'art/character-pilot-grips'
m=json.loads((OUT/'manifest.json').read_text())
C=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
def aim(cam,eye,focus):
    cam.location=eye;cam.rotation_euler=(focus-eye).to_track_quat('-Z','Y').to_euler()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for key,v in m['assets'].items():
    if args and key not in args:continue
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
    R=Matrix(v['mount']['rotation']);trans=Vector(v['mount']['translation'])
    focus=C@Vector(v['mount']['grip'])
    scene,cam=studio(focus,1,(0,-2,.4),(900,675))
    bpy.data.objects.remove(bpy.data.objects['Plane'],do_unlink=True)
    # Dedicated first person camera; camera mount is in the exported GLB, not
    # a rotation trick that only exists in the render.
    scene.cycles.samples=16
    scene.cycles.use_denoising=False
    scene.frame_set(1)
    cam.data.type='PERSP';cam.data.lens=22
    aim(cam,Vector((0,0,0)),Vector((0,1,0)))
    scene.render.filepath=str(OUT/'previews'/f'{key}-overview.jpg');bpy.ops.render.render(write_still=True)
    # Entire tool and cropped arm roots for separate model review.
    dg=bpy.context.evaluated_depsgraph_get()
    points=[obj.matrix_world@Vector(corner) for obj in bpy.context.scene.objects if obj.type=='MESH' for corner in obj.evaluated_get(dg).bound_box]
    lo=Vector(tuple(min(q[i] for q in points) for i in range(3)));hi=Vector(tuple(max(q[i] for q in points) for i in range(3)))
    center=(lo+hi)/2
    cam.data.type='ORTHO';cam.data.ortho_scale=(hi-lo).length*1.13
    aim(cam,center+Vector((.15,-2,.15)),center)
    scene.render.filepath=str(OUT/'previews'/f'{key}-whole.jpg');bpy.ops.render.render(write_still=True)
    for i,h in enumerate(v['hands']):
        orientation=Matrix(h.get('orientation',Matrix.Identity(3)))
        offset=Vector(h.get('offset',[0,0,0]))
        center=C@(R@(orientation@Vector(h['center'])+offset)+trans)
        # Palm and side views are aligned to each actual hand, not the camera.
        local_direction=Vector((.22 if h['side']=='R' else -.22,1.0,.32))
        eye=center+C@(R@orientation@local_direction)*.65
        aim(cam,eye,center);cam.data.ortho_scale=.29
        scene.render.filepath=str(OUT/'previews'/f'{key}-{i}-contact.jpg');bpy.ops.render.render(write_still=True)
    print('NATIVE PASS',key,len(arms),flush=True)
