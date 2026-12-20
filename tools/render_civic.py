"""Inspection renders using the real civic models. Roof cutaways are for
inspection only, not alternate assets. Town context is an illustrative studio render."""
import bpy,bmesh,json,math,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'art/architecture';P=A/'previews';M=json.loads((A/'manifest.json').read_text())
def import_asset(spec):
 bpy.ops.import_scene.gltf(filepath=str(ROOT/spec['model']['path']))
 objs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(objs)==1;obj=objs[0];assert len(obj.data.polygons)==spec['model']['triangles'];return obj
def material(label,color,rough=.9):
 m=bpy.data.materials.new(label);m.diffuse_color=(*color,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;return m
def plane():
 bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.018));bpy.context.object.data.materials.append(material('Studio meadow',(.25,.29,.19)))
def capture(eye,target,span,name,res=(780,620)):
 eye=Vector(eye);target=Vector(target);bpy.ops.object.camera_add(location=eye);cam=bpy.context.object;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span
 s=bpy.context.scene;s.camera=cam;world=bpy.data.worlds.new('Studio');s.world=world;world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.76,.83,.69,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.85
 bpy.ops.object.light_add(type='SUN');light=bpy.context.object;light.rotation_euler=(.36,-.48,-.35);light.data.energy=3.0;light.data.angle=.18
 s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.render.resolution_x=res[0];s.render.resolution_y=res[1];s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=str(P/f'{name}.jpg');bpy.ops.render.render(write_still=True)
requested=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
for key in [*M['civic'],'manor-house']:
 if requested and key not in requested:continue
 if key=='civic-square':continue
 bpy.ops.wm.read_factory_settings(use_empty=True);spec=M['buildings'][key];obj=import_asset(spec)
 # Remove actual roofing polygons; shorten upper wall/roof framing in the inspection view.
 # Coordinates are measured in Blender world Z, not local glTF axes.
 bm=bmesh.new();bm.from_mesh(obj.data)
 limit=4.05 if key=='manor-house' else 2.65 if key in ('village-hall','chapel') else 2.05 if key=='marketplace' else 2.38
 remove=[]
 for f in bm.faces:
  mat=obj.material_slots[f.material_index].material.name.lower();highest=max((obj.matrix_world@v.co).z for v in f.verts);avg=sum((obj.matrix_world@v.co).z for v in f.verts)/len(f.verts)
  front=key=='manor-house' and all((obj.matrix_world@v.co).y<-2.7 for v in f.verts)
  if front or 'thatch' in mat or 'shingle' in mat or (key=='marketplace' and 'linen' in mat and avg>1.7) or (avg>limit and highest>limit+.10):remove.append(f)
 bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(obj.data);bm.free()
 plane();span=max(spec['width'],spec['depth'])*1.67
 capture((span*.52,-span*.72,span*1.11),(0,0,.86),span,key+'-work-area')

if requested:sys.exit(0)

# Context render uses exactly the same model placements as the town test.
bpy.ops.wm.read_factory_settings(use_empty=True)
plane()
assets={**M['modules'],**M['buildings']}
for t in M['civicScene']:
 obj=import_asset(assets[t['asset']]);obj.location=(t['x'],-t['z'],0);obj.rotation_euler.z=t['yaw']
tree_manifest=json.loads((ROOT/'art/trees/manifest.json').read_text())
for species,x,z,scale in [('oak',-23,-2,.9),('birch',23,-13,.85),('pine',-18,-27,.85),('oak',24,18,.85),('birch',-24,21,.75)]:
 obj=import_asset({'model':tree_manifest['trees'][species]['lods'][0]});obj.location=(x,-z,0);obj.scale*=scale
capture((34,-53,42),(0,0,1),58,'town-overview',(1400,950))
