"""Render actual pack GLBs, check native imports, and show an authored village scene."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/outdoor'
M=json.loads((OUT/'manifest.json').read_text())
A=json.loads((ROOT/'art/architecture/manifest.json').read_text())['buildings']

def load(spec):
    bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['model']['path']))
    objs=[o for o in bpy.context.selected_objects if o.type=='MESH']
    assert len(objs)==1
    obj=objs[0]
    assert len(obj.data.polygons)==spec['model']['triangles']
    assert all(s.material for s in obj.material_slots)
    return obj

def render(name,target,span,eye,res=(560,460)):
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.014))
    ground=bpy.context.object
    mat=bpy.data.materials.new('Studio meadow');mat.diffuse_color=(.25,.29,.19,1)
    ground.data.materials.append(mat)
    target=Vector(target)
    bpy.ops.object.camera_add(location=Vector(eye))
    cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=span
    s=bpy.context.scene;s.camera=cam
    world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs[0].default_value=(.78,.85,.74,1)
    world.node_tree.nodes.get('Background').inputs[1].default_value=.85
    bpy.ops.object.light_add(type='SUN')
    light=bpy.context.object;light.rotation_euler=(.40,-.53,-.36);light.data.energy=2.6;light.data.angle=.20
    s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False
    s.render.threads_mode='FIXED';s.render.threads=4
    s.render.resolution_x=res[0];s.render.resolution_y=res[1];s.render.resolution_percentage=100
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
    s.render.filepath=str(OUT/'previews'/f'{name}.jpg');bpy.ops.render.render(write_still=True)

for key,spec in ({} if '--scenes-only' in sys.argv else M['assets']).items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o=load(spec);bounds=[o.matrix_world@Vector(c) for c in o.bound_box]
    lo=Vector([min(v[i] for v in bounds) for i in range(3)])
    hi=Vector([max(v[i] for v in bounds) for i in range(3)])
    assert abs(lo.z)<.0001,key
    target=(lo+hi)*.5;span=max(hi-lo)
    print('VERIFIED',key,spec['model']['triangles'],flush=True)
    render(key,target,span*1.65,target+Vector((span*1.6,-span*2.7,span*1.55)))

# Actual GLBs of all authored instances; camera isolates the three decorated yards.
bpy.ops.wm.read_factory_settings(use_empty=True)
for t in M['scene']:
    obj=load(M['assets'].get(t['asset']) or A[t['asset']])
    obj.location=(t['x'],-t['z'],0)
    obj.rotation_mode='XYZ';obj.rotation_euler.z=t['yaw']
render('village-overview',(0,0,0.8),38,(24,-34,36),(1140,900))
# Close views of the three prop clusters. Render each in isolation so adjacent
# roofs cannot obscure the pieces being reviewed.
for name,ids,target,eye,span in [
    ('cottage-yard',['cottage','cottage-barrel','cottage-bench','cottage-basket','washing','trough','cottage-crate'],(-8.8,-7,1.4),(-22,-19,15),11.8),
    ('merchant-yard',['merchant','merchant-cart','merchant-barrel1','merchant-barrel2','merchant-crate1','merchant-crate2','merchant-sack1','merchant-sack2','merchant-basket','merchant-bench'],(7.1,3.9,1.5),(-7,19,15),15.7),
    ('woodcutter-yard',['woodcutter','wood-stack1','wood-stack2','chopping','barrow','hay1','hay2','wood-open-barrel'],(-9,9,1.1),(8,-4,13),12.6)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for t in M['scene']:
        if t['id'] not in ids:continue
        obj=load(M['assets'].get(t['asset']) or A[t['asset']])
        obj.location=(t['x'],-t['z'],0)
        obj.rotation_mode='XYZ';obj.rotation_euler.z=t['yaw']
    render(name,target,span,eye,(800,640))
