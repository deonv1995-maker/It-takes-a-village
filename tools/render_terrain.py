"""Import each stone GLB, check triangles and render actual geometry previews."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/terrain';P=OUT/'previews';P.mkdir(exist_ok=True)
data=json.loads((OUT/'manifest.json').read_text())
for name,spec in data['assets'].items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['model']['path']))
 objs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(objs)==1
 obj=objs[0];tris=sum(len(o.data.polygons) for o in objs);assert tris==spec['model']['triangles'];print('VERIFIED',name,tris,flush=True)
 # Blender imports Y-up glTF as Z-up.
 bounds=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
 lo=Vector([min(p[i] for p in bounds) for i in range(3)]);hi=Vector([max(p[i] for p in bounds) for i in range(3)]);center=(lo+hi)*.5
 span=max(hi.x-lo.x,hi.y-lo.y,hi.z-lo.z,.2);target=Vector((center.x,center.y,max(.05,center.z)))
 bpy.ops.mesh.primitive_plane_add(size=span*20,location=(0,0,-.008));ground=bpy.context.object
 m=bpy.data.materials.new('Forest ground');m.diffuse_color=(.27,.31,.18,1);ground.data.materials.append(m)
 if name=='moss':eye=target+Vector((span*.65,-span*.90,span*2.6))
 else:eye=target+Vector((span*1.5,-span*2.4,span*1.0))
 bpy.ops.object.camera_add(location=eye);cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span*1.44
 s=bpy.context.scene;s.camera=cam;world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.7,.76,.66,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.65
 bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.45,-.55,-.4);light.data.energy=2.2;light.data.angle=.12
 s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=420;s.render.resolution_y=420;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.filepath=str(P/f'{name}.jpg');bpy.ops.render.render(write_still=True)
