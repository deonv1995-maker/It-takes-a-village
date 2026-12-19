"""Render an illustrative village overview using actual packed GLBs.
This studio render is not a capture of the browser or a performance benchmark.
"""
import bpy,json,math,random
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/architecture';m=json.loads((OUT/'manifest.json').read_text());assets={**m['modules'],**m['buildings']};bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path,loc,yaw=0,scale=1):
 bpy.ops.import_scene.gltf(filepath=str(ROOT/path));o=next(o for o in bpy.context.selected_objects if o.type=='MESH');o.location=loc;o.rotation_euler.z=yaw;o.scale=(scale,)*3;return o
def duplicate(model,loc,yaw=0,scale=1):
 o=model.copy();o.data=model.data;bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler.z=yaw;o.scale=(scale,)*3;return o
for t in m['scene']:load(assets[t['asset']]['model']['path'],(t['x'],-t['z'],0),t['yaw'])
# Painterly material swatches from the existing terrain kit, with world-scale repeating UV.
def surface(name,path,scale):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links
 tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ROOT/path));tx=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeVectorMath');mp.operation='SCALE';mp.inputs[3].default_value=scale
 l.new(tx.outputs['Object'],mp.inputs[0]);l.new(mp.outputs[0],tex.inputs[0]);l.new(tex.outputs['Color'],n.get('Principled BSDF').inputs['Base Color']);n.get('Principled BSDF').inputs['Roughness'].default_value=1;return mat
moss=surface('Mossy ground','art/terrain/textures/moss.jpg',.5)
trail=surface('Worn forest track','art/terrain/textures/trail.jpg',.65)
bpy.ops.mesh.primitive_plane_add(size=135,location=(0,-12,-.005));bpy.context.object.data.materials.append(moss)
verts=[];faces=[]
def pathx(z):return 3.5*math.sin(z*.067)+1.5*math.sin(z*.17)
for i in range(99):
 z=-22+i*.65;w=1.8+.13*math.sin(z*1.9)+.10*math.sin(z*.8)
 verts.extend([(pathx(z)-w,-z,.014),(pathx(z)+w,-z,.014)])
 if i:faces.append((i*2-2,i*2-1,i*2+1,i*2))
mesh=bpy.data.meshes.new('Village lane');mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new('Village lane',mesh);bpy.context.collection.objects.link(o);o.data.materials.append(trail)
tree=json.loads((ROOT/'art/trees/manifest.json').read_text())['trees'];random.seed(1995);treepref={}
for k in tree:
 treepref[k]=load(tree[k]['lods'][1]['path'],(0,0,-200))
for i in range(60):
 x=random.uniform(-28,28);z=random.uniform(-23,37)
 if (x/14)**2+((z-13)/23)**2<1 or abs(x-pathx(z))<4 or (z>23 and abs(x)<21):continue
 k=random.choice(list(tree));duplicate(treepref[k],(x,-z,0),random.random()*math.tau,random.uniform(.75,1.22))
for z in [-22,-32,-43]:
 for x in range(-34,35,5):
  k=random.choice(list(tree));duplicate(treepref[k],(x+random.uniform(-1,1),-z+random.uniform(-1,1),0),random.random()*math.tau,random.uniform(.90,1.45))
for k in treepref:bpy.data.objects.remove(treepref[k],do_unlink=True)
vegetation=json.loads((ROOT/'art/vegetation/manifest.json').read_text())['assets'];rock=json.loads((ROOT/'art/terrain/manifest.json').read_text())['assets']
pref={}
for k in ['fern','grass','wildflower','mushrooms','berry-bush']:pref[k]=load(vegetation[k]['model']['path'],(0,0,-200))
for k in ['moss-boulder','loose-stone','pebbles']:pref[k]=load(rock[k]['model']['path'],(0,0,-200))
for j in range(175):
 z=random.uniform(-18,34);x=pathx(z)+random.choice([-1,1])*random.uniform(2.7,11)
 if any(abs(x-t['x'])<4.5 and abs(z-t['z'])<4 for t in m['scene']):continue
 k=random.choice(list(pref));duplicate(pref[k],(x,-z,0),random.random()*math.tau,random.uniform(.65,1.30))
for k in pref:bpy.data.objects.remove(pref[k],do_unlink=True)
s=bpy.context.scene;s.world=bpy.data.worlds.new('Village sky');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.68,.78,.91,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.72
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(.54,-.52,-.45);sun.data.energy=3.0;sun.data.angle=.095
eye=Vector((1.5,-42,9.6));target=Vector((.5,-13.4,1.8));bpy.ops.object.camera_add(location=eye);cam=bpy.context.object;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=32;s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=6;s.render.resolution_x=1080;s.render.resolution_y=608;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=str(OUT/'previews/village-overview.jpg');bpy.ops.render.render(write_still=True)
