"""Render and verify the actual character and first-person arm GLBs in Blender."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animal_preview import setup,import_model,studio,render,ROOT
from mathutils import Vector
import bpy
OUT=ROOT/'art/characters'
m=json.loads((OUT/'manifest.json').read_text())
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
def ok(k):return not requested or k in requested
for k,v in m['assets'].items():
    if not ok(k):continue
    setup();import_model(v,1);setup();import_model(v)
    s,cam=studio(Vector((0,0,v['height']*.50)),v['height']*1.15,(.60,-3.2,.13),(640,820));s.cycles.samples=16;render(s,k,OUT)
    x,y,z=v['anchors']['head'];center=Vector((x,-z,y));span=.41 if v['age']!='child' else .34
    cam.data.ortho_scale=span;eye=center+Vector((.48,-3.0,.10))*span;cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=700;s.render.resolution_y=620;render(s,k+'-face',OUT)
for k,v in m['hands'].items():
    if not ok(k):continue
    setup();import_model(v,1);setup();obj=import_model(v);obj.location.z=.54
    center=Vector((0,.21,.53));s,cam=studio(center,.78,(1.5,-.8,2.6),(800,620));s.cycles.samples=16;render(s,k,OUT)
    if v['pose']=='grip':
        eq=json.loads((ROOT/'art/equipment/manifest.json').read_text())
        item=eq['assets']['stone-axe'] if 'assets' in eq else eq['items']['stone-axe']
        bpy.ops.import_scene.gltf(filepath=str(ROOT/item['model']['path']))
        g=item['grip'];g=g['position'] if isinstance(g,dict) else g
        for o in bpy.context.selected_objects:
            if o.type=='MESH':o.location+=Vector((-g[0],g[2],.54-g[1]))
        render(s,k+'-axe',OUT)
if ok('lineup'):
    setup()
    for i,(k,v) in enumerate(m['assets'].items()):
        o=import_model(v);o.location.x=(i-5.5)*.68
    s,_=studio(Vector((0,0,.93)),8.7,(.03,-2.8,.07),(1800,500));s.cycles.samples=16;render(s,'lineup',OUT)
