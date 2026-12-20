"""Native Blender pose inspection for the isolated axe action candidate.

Run: blender -b -t 4 -P tools/render_pilot_axe_action.py
The candidate must first be generated with build_pilot_axe_action.py.
"""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from animal_preview import setup, studio, ROOT

OUT = ROOT/'art/character-pilot-actions'

def main(out_dir=OUT, clip_name="chop"):
    manifest = json.loads((out_dir/'manifest.json').read_text())
    clip = manifest['clips'][clip_name]
    impact, duration = clip['impactSeconds'], clip['seconds']
    setup()
    bpy.ops.import_scene.gltf(filepath=str(ROOT/manifest['path']))
    assert any(obj.type=='ARMATURE' for obj in bpy.context.scene.objects)
    chop_tracks = 0
    for obj in bpy.context.scene.objects:
        if obj.animation_data:
            obj.animation_data.action=None
            for track in obj.animation_data.nla_tracks:
                track.mute = track.name != clip_name
                chop_tracks += int(not track.mute)
    assert chop_tracks, 'Blender did not import the chop animation'
    scene,cam=studio(Vector((.18,.63,-.2)),1,(0,-2,.4),(640,480))
    bpy.data.objects.remove(bpy.data.objects['Plane'],do_unlink=True)
    cam.data.type='PERSP'
    cam.data.lens=22
    cam.location=(0,0,0)
    cam.rotation_euler=Vector((0,1,0)).to_track_quat('-Z','Y').to_euler()
    scene.cycles.samples=8
    out=out_dir/'previews'
    out.mkdir(exist_ok=True)
    phases=[('ready',0),('windup',impact*.706),('impact',impact),
            ('recovery',impact+(duration-impact)*.574),('return',duration)]
    if clip_name=='dig':
        phases=[('ready',0),('windup',impact*.48),('impact',impact),
                ('scoop',impact+(duration-impact)*.216),
                ('lift',impact+(duration-impact)*.686),('return',duration)]
    fps=scene.render.fps/scene.render.fps_base
    for label,t in phases:
        f=1+t*fps
        scene.frame_set(int(f),subframe=f-int(f))
        scene.render.filepath=str(out/f'{label}.jpg')
        bpy.ops.render.render(write_still=True)
        print('RENDER',label,flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args == ['hammer']:
        main(OUT/'hammer', 'build_strike')
    elif len(args)==2 and args[0]=='shovel' and args[1] in ('man','woman'):
        main(OUT/'shovel'/args[1], 'dig')
    elif not args:
        main()
    else:
        raise SystemExit('Expected no arguments, -- hammer or -- shovel man|woman')
