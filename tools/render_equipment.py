"""Render actual equipment GLBs and isolated bench exhibits."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/equipment'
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

only=next((a.split('=',1)[1].split(',') for a in sys.argv if a.startswith('--only=')),None)
for key,spec in M['assets'].items():
    if only and key not in only:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o=load(spec);bounds=[o.matrix_world@Vector(c) for c in o.bound_box]
    lo=Vector([min(v[i] for v in bounds) for i in range(3)])
    hi=Vector([max(v[i] for v in bounds) for i in range(3)])
    assert abs(lo.z)<.0001,key
    target=(lo+hi)*.5;span=max(hi-lo)
    print('VERIFIED',key,spec['model']['triangles'],flush=True)
    eye=target+Vector((span*.65,-span*1.35,span*2.7)) if spec['kind']!='station' else target+Vector((span*1.6,-span*2.7,span*1.55))
    render(key,target,span*1.48,eye)
# Each bench exhibits actual resting models on the source surface in local coordinates.
for t in M['displays']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    load(M['assets']['workbench'])
    for item in M['scene']:
        if item.get('parent')!=t['id']:continue
        obj=load(M['assets'][item['asset']]);obj.location=(item['localX'],-item['localZ'],item['elevation'])
    render(t['id']+'-display',(0,0,.78),3.35,(.3,-2.9,5.8),(900,660))
