"""Render and verify the actual GLBs with a fixed camera per building family."""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/construction'
M=json.loads((OUT/'manifest.json').read_text())
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
for family,group in M['families'].items():
    complete=M['assets'][group['stages'][-1]]
    span=max(complete['width']+1.10,complete['depth']+2.20,complete['height'])
    center=Vector((0,-.18,complete['height']*.36))
    eye=center+Vector((span*1.65,-span*2.4,span*1.80))
    for key in group['stages']:
        if requested and key not in requested:continue
        spec=M['assets'][key];bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['model']['path']))
        objs=[o for o in bpy.context.selected_objects if o.type=='MESH']
        assert len(objs)==1
        obj=objs[0];assert len(obj.data.polygons)==spec['model']['triangles'];assert all(slot.material for slot in obj.material_slots)
        print('VERIFIED',key,spec['model']['triangles'],flush=True)
        bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.012));ground=bpy.context.object
        material=bpy.data.materials.new('Studio meadow');material.diffuse_color=(.25,.29,.19,1);ground.data.materials.append(material)
        bpy.ops.object.camera_add(location=eye);cam=bpy.context.object
        cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span*1.55
        s=bpy.context.scene;s.camera=cam
        world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True
        world.node_tree.nodes.get('Background').inputs[0].default_value=(.78,.85,.74,1)
        world.node_tree.nodes.get('Background').inputs[1].default_value=.85
        bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.40,-.53,-.36);light.data.energy=2.6;light.data.angle=.20
        s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4
        s.render.resolution_x=820;s.render.resolution_y=700;s.render.resolution_percentage=100
        s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=91
        s.render.filepath=str(OUT/'previews'/f'{key}.jpg');bpy.ops.render.render(write_still=True)
