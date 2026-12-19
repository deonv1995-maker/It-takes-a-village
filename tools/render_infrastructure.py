"""Inspection renders using the real infrastructure models. Roof cutaways are for
inspection only, not alternate assets. Infrastructure context is an illustrative studio render."""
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

for key in ('resource-storage','food-storage'):
 bpy.ops.wm.read_factory_settings(use_empty=True);spec=M['buildings'][key];obj=import_asset(spec)
 bm=bmesh.new();bm.from_mesh(obj.data);remove=[]
 for f in bm.faces:
  mat=obj.material_slots[f.material_index].material.name.lower();highest=max((obj.matrix_world@v.co).z for v in f.verts);avg=sum((obj.matrix_world@v.co).z for v in f.verts)/len(f.verts)
  if 'thatch' in mat or 'shingle' in mat or (avg>2.38 and highest>2.48):remove.append(f)
 bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(obj.data);bm.free()
 plane();span=max(spec['width'],spec['depth'])*1.82
 capture((span*.52,-span*.72,span*1.11),(0,0,.86),span,key+'-work-area')
# Render the actual models in the authored layout; illustrative studio view.
bpy.ops.wm.read_factory_settings(use_empty=True)
r=M['infrastructureWater'];g=M['infrastructureGrade']
def center(z):return r['centerX']+r['meander']*(math.sin(z*.075)+.35*math.sin(z*.19))
def sm(a,b,x):t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def ground(x,z):
 d=abs(x-center(z));outer=r['halfWidth']+r['bankWidth'];top=max(0,r['level']+.7)
 if d>outer+2.5:return 0
 if d>outer:return top*(1-sm(outer,outer+2.5,d))
 bed=r['level']-r['depth']+.12*math.sin(z*.16+x*.44)
 return bed+(top-bed)*sm(r['halfWidth']-1.8,outer,d)
def mesh(name,verts,faces,mat):
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update();o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o
verts=[];faces=[];nx=101;nz=89
for j in range(nz):
 z=-30+j*.7
 for i in range(nx):x=-26+i*.7;verts.append((x,-z,ground(x,z)))
for j in range(nz-1):
 for i in range(nx-1):a=j*nx+i;faces.append((a,a+nx,a+nx+1,a+1))
mesh('Sculpted riverbank',verts,faces,material('Meadow earth',(.23,.29,.15)))
verts=[];faces=[]
for j in range(nz):
 z=-30+j*.7
 for side in [-1,1]:verts.append((center(z)+side*(r['halfWidth']+r['bankWidth']),-z,r['level']))
 if j<nz-1:a=j*2;faces.append((a,a+2,a+3,a+1))
water=material('River studio water',(.13,.30,.27),.27);nodes=water.node_tree.nodes;links=water.node_tree.links;noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=14;noise.inputs['Detail'].default_value=2;bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.10;links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],nodes.get('Principled BSDF').inputs['Normal'])
mesh('River',verts,faces,water)
for t in M['infrastructureScene']:
 obj=import_asset(M['buildings'][t['asset']]);obj.location=(t['x'],-t['z'],t.get('elevation',ground(t['x'],t['z'])));obj.rotation_mode='XYZ';obj.rotation_euler.z=t['yaw']
tree_manifest=json.loads((ROOT/'art/trees/manifest.json').read_text())
for species,x,z,scale in [('oak',-20,-13,.9),('birch',-20,16,.85),('pine',37,-23,.85),('oak',40,22,.82)]:
 obj=import_asset({'model':tree_manifest['trees'][species]['lods'][0]});obj.location=(x,-z,ground(x,z));obj.scale*=scale
capture((43,-51,42),(9,0,1),64,'infrastructure-overview',(1400,950))
