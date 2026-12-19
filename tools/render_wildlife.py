"""Native import verification and actual model previews; independent of WebGL."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/wildlife'
M=json.loads((OUT/'manifest.json').read_text())
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def import_model(spec,lod=0):
    v=spec['lods'][lod];bpy.ops.import_scene.gltf(filepath=str(ROOT/v['path']))
    obj=[o for o in bpy.context.selected_objects if o.type=='MESH']
    assert len(obj)==1 and len(obj[0].data.polygons)==v['triangles']
    assert len(obj[0].material_slots)==1 and obj[0].material_slots[0].material
    print('VERIFIED',v['path'],v['triangles'],flush=True);return obj[0]
def studio(center,span,direction,ratio=(800,620)):
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.008))
    ground=bpy.context.object;mat=bpy.data.materials.new('Meadow studio');mat.diffuse_color=(.17,.24,.15,1);ground.data.materials.append(mat)
    eye=center+Vector(direction)*span
    bpy.ops.object.camera_add(location=eye);cam=bpy.context.object;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span
    s=bpy.context.scene;s.camera=cam
    world=bpy.data.worlds.new('Soft forest sky');s.world=world;world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.79,.87,.77,1);world.node_tree.nodes['Background'].inputs[1].default_value=.65
    bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.38,-.5,-.44);light.data.energy=2.8;light.data.angle=.18
    s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4
    s.render.resolution_x=ratio[0];s.render.resolution_y=ratio[1];s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
    return s,cam
def render(s,name):
    s.render.filepath=str(OUT/'previews'/f'{name}.jpg');bpy.ops.render.render(write_still=True)
for key,v in M['assets'].items():
    if requested and key not in requested:continue
    setup();import_model(v,1);setup();import_model(v,0)
    b=v['bounds'];center=Vector(((b['min'][0]+b['max'][0])/2,-(b['min'][2]+b['max'][2])/2,v['height']*.48))
    span=max((b['max'][2]-b['min'][2])*1.26,v['height']*1.52)
    # glTF +Z forward imports as Blender -Y; reveal face and one flank.
    s,cam=studio(center,span,(2.1,-1.6,.82));render(s,key)
    eye=center+Vector((2.6,-.06,.52))*span;cam.location=eye;cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler()
    render(s,key+'-profile')
if not requested or 'lineup' in requested:
    setup()
    ordered=['red-deer-stag','red-deer-doe','grey-wolf','wild-boar','red-fox','badger','brown-hare','european-rabbit']
    x=-4.2
    for key in ordered:
        v=M['assets'][key];obj=import_model(v);obj.rotation_mode='XYZ';obj.rotation_euler.z+=.92
        extent=max(v['width'],v['bounds']['max'][2]-v['bounds']['min'][2])*.86
        obj.location.x=x+extent/2;x+=extent+.30
    center=Vector(((x-4.2)/2,0,.86));s,_=studio(center,x+4.2+.60,(.05,-2.8,.77),(1440,530));render(s,'lineup')
