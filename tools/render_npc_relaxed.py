"""Native Blender import and actual posed previews for the relaxed NPC pack."""
import json,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import ROOT,setup,studio
from render_npc_pilot import load,select,render
OUT=ROOT/'art/npc-relaxed'
def main():
    assets=json.loads((OUT/'manifest.json').read_text())['assets'];dest=OUT/'previews';dest.mkdir(exist_ok=True)
    for key,a in assets.items():
        for lod in (0,1):
            setup();objects=load(a,lod)
            if lod==1:continue
            s,cam=studio(Vector((0,0,a['height']*.51)),a['height']*1.12,(1.0,-3.2,.05),(480,640))
            for clip,phase in [('idle',.22),('walk',.35)]:
                select(objects,clip);t=1+a['clips'][clip]['seconds']*s.render.fps*phase;s.frame_set(int(t),subframe=t-int(t))
                render(s,cam,dest/f'{key}-{clip}.jpg')
        print('NATIVE PASS',key,flush=True)
if __name__=='__main__':main()
