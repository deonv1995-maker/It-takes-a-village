"""Native camera-space preview and cross-hand mesh overlap review.

The existing torch pilot is female and the one-handed axe/hammer pilots are
male: mixed-character pairs are a layout/collision study, not final art.
Run with Blender after building axe, hammer, torch candidates.
"""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,studio,ROOT
OUT=ROOT/'art/character-pilot-actions'

def load(folder):
    manifest=json.loads((folder/'manifest.json').read_text())
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/manifest['path']))
    return manifest, [o for o in bpy.context.scene.objects if o not in before]

def select(objects,name):
    found=0
    for o in objects:
        if not o.animation_data:continue
        o.animation_data.action=None
        for track in o.animation_data.nla_tracks:
            track.mute=track.name!=name
            found+=int(not track.mute)
    assert found,name

def bvh(o,dg):
    e=o.evaluated_get(dg);mesh=e.to_mesh()
    try:
        verts=[e.matrix_world@v.co for v in mesh.vertices]
        return BVHTree.FromPolygons(verts,[p.vertices[:] for p in mesh.polygons])
    finally:e.to_mesh_clear()

def camera():
    s,cam=studio(Vector((0,.63,-.2)),1,(0,-2,.4),(640,480))
    bpy.data.objects.remove(bpy.data.objects['Plane'],do_unlink=True)
    cam.data.type='PERSP';cam.data.lens=22
    cam.location=(0,0,0)
    cam.rotation_euler=Vector((0,1,0)).to_track_quat('-Z','Y').to_euler()
    s.cycles.samples=8
    return s

def frame(s,t):
    f=1+t*s.render.fps/s.render.fps_base
    s.frame_set(int(f),subframe=f-int(f))

def render(s,t,path):
    frame(s,t)
    s.render.filepath=str(path);bpy.ops.render.render(write_still=True)

def main():
    out=OUT/'torch/previews';out.mkdir(exist_ok=True)
    setup();m,left=load(OUT/'torch');s=camera()
    for name,clip in m['clips'].items():
        select(left,name)
        for label,t in [('start',0),('mid',clip['seconds']*.5),('end',clip['seconds'])]:
            render(s,t,out/f'{name}-{label}.jpg')
    for folder,action in [(OUT,'chop'),(OUT/'hammer','build_strike')]:
        setup();m,left=load(OUT/'torch');r,right=load(folder)
        select(left,'torch_walk');select(right,action);s=camera()
        duration=r['clips'][action]['seconds']
        # Check triangle intersections at independent walking/action samples.
        # This is a sampled screen-space staging check, not physics/IK.
        # The glTF importer also creates hidden Icosphere bone display shapes.
        # Only the two serialized render meshes have material slots.
        left_mesh=[o for o in left if o.type=='MESH' and len(o.data.materials)]
        right_mesh=[o for o in right if o.type=='MESH' and len(o.data.materials)]
        assert len(left_mesh)==len(right_mesh)==2,([o.name for o in left_mesh],[o.name for o in right_mesh])
        def snapshots(objects,duration,count):
            result=[]
            for i in range(count):
                t=duration*i/(count-1);frame(s,t)
                dg=bpy.context.evaluated_depsgraph_get()
                result.append([bvh(o,dg) for o in objects])
            return result
        right_poses=snapshots(right_mesh,duration,29)
        n=0
        for left_clip in ('torch_idle','torch_walk'):
            select(left,left_clip)
            left_poses=snapshots(left_mesh,m['clips'][left_clip]['seconds'],13)
            for i,a in enumerate(left_poses):
                for j,b in enumerate(right_poses):
                    assert not any(x.overlap(y) for x in a for y in b),(action,left_clip,i,j)
                    n+=1
        select(left,'torch_walk')
        for label,t in [('ready',0),('impact',r['clips'][action]['impactSeconds']),('return',duration)]:
            render(s,t,out/f'paired-{action}-{label}.jpg')
        print('PAIR PASS',action,n,'independent phase pairs',flush=True)
if __name__=='__main__': main()
