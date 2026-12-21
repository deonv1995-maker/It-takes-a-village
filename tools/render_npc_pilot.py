"""Render exact NPC GLBs, with native Blender import and skin validation."""
import sys,json
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,studio,ROOT
OUT=ROOT/'art/npc-pilot'

def load(spec,lod):
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['lods'][lod]['path']))
    objects=[o for o in bpy.context.scene.objects if o not in before]
    arm=[o for o in objects if o.type=='ARMATURE']
    meshes=[o for o in objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
    assert len(arm)==len(meshes)==1
    assert len(arm[0].data.bones)==17 and len(meshes[0].data.polygons)==spec['lods'][lod]['triangles']
    return objects

def select(objects,clip):
    found=0
    for o in objects:
        if o.animation_data:
            o.animation_data.action=None
            for tr in o.animation_data.nla_tracks:
                tr.mute=tr.name!=clip
                found+=int(not tr.mute)
    if clip:assert found

def render(scene,cam,path):
    scene.render.filepath=str(path);scene.cycles.samples=8;bpy.ops.render.render(write_still=True)

def main():
    m=json.loads((OUT/'manifest.json').read_text())
    out=OUT/'previews';out.mkdir(exist_ok=True)
    for key,spec in m['assets'].items():
        for lod in (0,1):
            setup();objects=load(spec,lod)
            select(objects,None)
            center=Vector((0,0,spec['height']*.5))
            s,cam=studio(center,spec['height']*1.13,(1.1,-3.2,.15),(480,640))
            s.frame_set(1)
            render(s,cam,out/f'{key}-lod{lod}.jpg')
            if lod==0:
                select(objects,'walk');duration=m['clips']['walk']['seconds']
                t=1+duration*s.render.fps*.35;s.frame_set(int(t),subframe=t-int(t))
                render(s,cam,out/f'{key}-walk.jpg')
        print('NATIVE PASS',key,flush=True)
if __name__=='__main__':main()
