"""Inspection renders using the real production models. Roof cutaways are for
inspection only, not alternate assets. River context is an illustrative studio render."""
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
for key in M['production']:
 if key=='fishing-dock':continue
 bpy.ops.wm.read_factory_settings(use_empty=True);spec=M['buildings'][key];obj=import_asset(spec)
 # Remove actual roofing polygons; shorten upper wall/roof framing in the inspection view.
 # Coordinates are measured in Blender world Z, not local glTF axes.
 bm=bmesh.new();bm.from_mesh(obj.data)
 limit=2.0 if key in ('woodcutter-lodge','pottery-workshop') else 2.38
 remove=[]
 for f in bm.faces:
  mat=obj.material_slots[f.material_index].material.name.lower();highest=max((obj.matrix_world@v.co).z for v in f.verts);avg=sum((obj.matrix_world@v.co).z for v in f.verts)/len(f.verts)
  if 'thatch' in mat or 'shingle' in mat or (avg>limit and highest>limit+.10):remove.append(f)
 bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(obj.data);bm.free()
 plane();span=max(spec['width'],spec['depth'])*1.67
 capture((span*.52,-span*.72,span*1.11),(0,0,.86),span,key+'-work-area')
if '--' in sys.argv and 'work-areas' in sys.argv[sys.argv.index('--')+1:]:raise SystemExit(0)
# Actual riverside models, same nominal placements and water level as the browser.
bpy.ops.wm.read_factory_settings(use_empty=True);r=M['productionWater'];layout={t['asset']:t for t in M['productionScene']}
def raw(x,z):return .95*math.sin(x*.075+z*.045)+.65*math.sin(z*.13-x*.075)+.20*math.sin(x*.32+z*.2)
def center(z):return r['centerX']+r['meander']*(math.sin(z*.075)+.35*math.sin(z*.19))
def sm(a,b,x):t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def ground(x,z):
 t=layout['fishing-hut'];u=(z-t['z']);v=-(x-t['x']);dist=math.hypot(max(0,abs(u)-3),max(0,abs(v)-2));f=sm(1.75,4.5,dist);base=raw(t['x'],t['z'])*(1-f)+raw(x,z)*f
 d=abs(x-center(z));outer=r['halfWidth']+r['bankWidth'];top=max(base,r['level']+.7)
 if d>outer+2.5:return base
 if d>outer:return top+(base-top)*sm(outer,outer+2.5,d)
 bed=r['level']-r['depth']+.12*math.sin(z*.16+x*.44)
 return bed+(top-bed)*sm(r['halfWidth']-1.8,outer,d)
def mesh(name,verts,faces,mat):
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update();o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o);o.data.materials.append(mat);return o
verts=[];faces=[];nx=81;nz=91
for j in range(nz):
 z=-12+j*.7
 for i in range(nx):x=8+i*.7;verts.append((x,-z,ground(x,z)))
for j in range(nz-1):
 for i in range(nx-1):a=j*nx+i;faces.append((a,a+nx,a+nx+1,a+1))
mesh('Sculpted riverbank',verts,faces,material('Meadow earth',(.20,.29,.13)))
verts=[];faces=[]
for j in range(nz):
 z=-12+j*.7
 for side in [-1,1]:verts.append((center(z)+side*(r['halfWidth']+r['bankWidth']),-z,r['level']))
 if j<nz-1:a=j*2;faces.append((a,a+2,a+3,a+1))
water=material('River studio water',(.13,.30,.27),.27);nodes=water.node_tree.nodes;links=water.node_tree.links;noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=14;noise.inputs['Detail'].default_value=2;bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.10;links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],nodes.get('Principled BSDF').inputs['Normal'])
mesh('River',verts,faces,water)
for key,t in layout.items():
 if key not in ('fishing-hut','fishing-dock'):continue
 o=import_asset(M['buildings'][key]);o.location=(t['x'],-t['z'],t.get('elevation',ground(t['x'],t['z'])));o.rotation_euler.z=t['yaw']
# Reuse original vegetation models to contextualise the bank, not an invented screenshot.
tree_manifest=json.loads((ROOT/'art/trees/manifest.json').read_text())
for species,x,z,scale in [('oak',24,10,1),('birch',27,28,.85),('pine',20,22,.85),('birch',55,17,.92),('oak',56,29,.86)]:
 info=tree_manifest['trees'][species]['lods'][0];obj=import_asset({'model':info});obj.location=(x,-z,ground(x,z));obj.scale*=scale
capture((57,-40,23),(35,-19,1.25),34,'riverside-overview',(1280,830))
