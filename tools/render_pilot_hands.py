"""Render the exact first-person glTF clips in a camera-space review."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,studio,ROOT
from mathutils import Vector
import bpy
OUT=ROOT/'art/character-pilot-hands';m=json.loads((OUT/'manifest.json').read_text())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
sample='--sample' in args
for key,v in m['assets'].items():
    if sample and key not in ('pilot-man-r','pilot-man-r-axe','pilot-woman-l','pilot-woman-l-torch'):continue
    setup();lod=v['lods'][0]
    bpy.ops.import_scene.gltf(filepath=str(ROOT/lod['path']))
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH' and any(mod.type=='ARMATURE' for mod in o.modifiers))
    assert len(arm.data.bones)==lod['jointCount'] and len(mesh.data.polygons)==lod['triangles']
    side=1 if v['side']=='R' else -1
    center=Vector((.10 if v.get('tool') else 0,.10,-.025))
    scene,cam=studio(center,.68 if v.get('tool') else .46,(side*.65,2.4,-1.5),(360,300))
    # Camera-space orientation: behind and above the dorsal surface. The forearm
    # continues toward the lower edge rather than being displayed as a detached body.
    eye=Vector((-side*.13,.52,-.46))
    focus=Vector((.12 if v.get('tool') else 0,.055,-.035))
    cam.location=eye;cam.rotation_euler=(focus-eye).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP';cam.data.lens=29 if v.get('tool') else 45
    # Camera roll keeps the arm trailing toward the bottom of the screen.
    from mathutils import Matrix
    forward=(eye-focus).normalized();right=Vector((1,0,0));right=(right-forward*right.dot(forward)).normalized()
    up=forward.cross(right)
    if up.dot(Vector((0,-1,0)))<0:right=-right;up=-up
    cam.rotation_euler=Matrix((right,up,forward)).transposed().to_euler()
    bpy.data.objects['Plane'].location.z=-1.4
    bpy.ops.object.light_add(type='AREA',location=(.3,.45,-.1))
    fill=bpy.context.object;fill.data.energy=22;fill.data.size=1.1;fill.rotation_euler=(-fill.location).to_track_quat('-Z','Y').to_euler()
    scene.cycles.samples=12;scene.cycles.use_denoising=False;scene.render.fps=m['fps']
    scene.render.image_settings.file_format='PNG';arm.animation_data.action=None
    for clip in v['clips']:
        for tr in arm.animation_data.nla_tracks:tr.mute=tr.name!=clip
        strip=next(tr.strips[0] for tr in arm.animation_data.nla_tracks if tr.name==clip)
        target=OUT/'frames'/f'{key}-{clip}';target.mkdir(parents=True,exist_ok=True)
        for i in ([0,6] if sample else range(m['previewFrames'])):
            frame=strip.frame_start+(strip.frame_end-strip.frame_start)*i/m['previewFrames']
            scene.frame_set(int(frame),subframe=frame-int(frame))
            scene.render.filepath=str(target/f'{i:02}.png');bpy.ops.render.render(write_still=True)
        # Palm-side close-up reveals individual knuckles and tool contact.
        if clip in ('grip','carry'):
            oldloc,oldrot,oldtype,oldlens=cam.location.copy(),cam.rotation_euler.copy(),cam.data.type,cam.data.lens
            focus=Vector((0,-.015,0));eye=focus+Vector((side*.15,.20,.65))
            cam.location=eye;cam.rotation_euler=(focus-eye).to_track_quat('-Z','Y').to_euler()
            cam.data.type='ORTHO';cam.data.ortho_scale=.31
            scene.render.resolution_x=640;scene.render.resolution_y=480;scene.cycles.samples=32
            for phase in ([0,6] if clip=='grip' else [0]):
                frame=strip.frame_start+(strip.frame_end-strip.frame_start)*phase/m['previewFrames']
                scene.frame_set(int(frame),subframe=frame-int(frame))
                scene.render.filepath=str(OUT/'previews'/f'{key}-detail-{phase}.png')
                bpy.ops.render.render(write_still=True)
            cam.location=oldloc;cam.rotation_euler=oldrot;cam.data.type=oldtype;cam.data.lens=oldlens
            scene.render.resolution_x=360;scene.render.resolution_y=300;scene.cycles.samples=12
        print('NATIVE PASS',key,clip,flush=True)
