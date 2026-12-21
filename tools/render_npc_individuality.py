"""Native import check and close/full-body review of 11E.7b."""
import sys,json
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_npc_pilot import load,render,select
from animal_preview import setup,studio,ROOT
OUT=ROOT/'art/npc-individuality'
def frame(s,cam,center,span,view,res):
    eye=center+Vector(view)*span
    cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=span
    s.render.resolution_x,s.render.resolution_y=res
def main():
    m=json.loads((OUT/'manifest.json').read_text());out=OUT/'previews';out.mkdir(exist_ok=True)
    for key,a in m['assets'].items():
        for lod in (0,1):
            setup();objects=load(a,lod);select(objects,None);h=a['height']
            s,cam=studio(Vector((0,0,h*.50)),h*1.13,(1.1,-3.2,.15),(480,640));s.frame_set(1)
            render(s,cam,out/f'{key}-lod{lod}.jpg')
            if lod==0:
                center=Vector((0,-a['anchors']['head'][2],a['anchors']['head'][1]+.005))
                for name,view in [('face',(0.28,-3.2,.12)),('back',(1.7,3.0,.1))]:
                    frame(s,cam,center,.42,view,(480,480))
                    render(s,cam,out/f'{key}-{name}.jpg')
                # Reuse the same gait and verify a sampled posed render.
                frame(s,cam,Vector((0,0,h*.50)),h*1.13,(1.1,-3.2,.15),(480,640))
                select(objects,'walk');t=1+m['clips']['walk']['seconds']*s.render.fps*.35;s.frame_set(int(t),subframe=t-int(t));render(s,cam,out/f'{key}-walk.jpg')
        print('NATIVE PASS',key,flush=True)
if __name__=='__main__':main()
