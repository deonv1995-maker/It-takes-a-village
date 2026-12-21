"""Native review: full body, face and rear age silhouettes, lower LOD, gait."""
import sys,json
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_npc_pilot import load,render,select
from render_npc_individuality import frame
from animal_preview import setup,studio,ROOT
OUT=ROOT/'art/npc-ages'
def main():
    m=json.loads((OUT/'manifest.json').read_text());out=OUT/'previews';out.mkdir(exist_ok=True)
    for key,a in m['assets'].items():
        h=a['height']
        for lod in (0,1):
            setup();o=load(a,lod);select(o,None)
            center=Vector((0,0,h*.50));s,cam=studio(center,h*1.13,(1.1,-3.2,.15),(480,640));s.frame_set(1)
            render(s,cam,out/f'{key}-lod{lod}.jpg')
            if key=='village-child':
                face_center=Vector((0,-a['anchors']['head'][2],a['anchors']['head'][1]+.005))
                face_span=max(.37,(h-a['anchors']['neck'][1])*1.65)
                for tag,view in [('face-detail',(.28,-3.2,.12)),('threequarter',(2.2,-2.,.1))]:
                    frame(s,cam,face_center,face_span,view,(640,640))
                    render(s,cam,out/f'{key}-lod{lod}-{tag}.jpg')
            if lod==0:
                frame(s,cam,center,h*1.13,(3.2,-.08,0),(480,640));render(s,cam,out/f'{key}-profile.jpg')
                head=Vector((0,-a['anchors']['head'][2],a['anchors']['head'][1]+.005));span=max(.37,(h-a['anchors']['neck'][1])*1.65)
                frame(s,cam,head,span,(.28,-3.2,.12),(480,480));render(s,cam,out/f'{key}-face.jpg')
                frame(s,cam,center,h*1.13,(1.1,-3.2,.15),(480,640));select(o,'walk');t=1+m['clips'][key]['walk']['seconds']*s.render.fps*.35;s.frame_set(int(t),subframe=t-int(t));render(s,cam,out/f'{key}-walk.jpg')
        print('NATIVE PASS',key,flush=True)
    # Physically scaled lineup: all candidates stand on the same ground.
    setup()
    for i,(key,a) in enumerate(m['assets'].items()):
        o=load(a,0);select(o,None)
        for x in o:
            if x.parent is None:x.location.x+=(i-2)*.74
    s,cam=studio(Vector((0,0,.88)),3.95,(.02,-3.2,.04),(1440,740));s.frame_set(1)
    render(s,cam,out/'lineup.jpg')
if __name__=='__main__':main()
