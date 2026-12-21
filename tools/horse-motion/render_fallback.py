"""Render exact JS-evaluated gait samples in Blender for no-WebGL review."""
from pathlib import Path
import sys, math
import bpy,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from animal_preview import ROOT,setup,import_model,studio
import json
out=Path(sys.argv[sys.argv.index('--')+1])
spec=json.loads((ROOT/'art/equine-master/manifest.json').read_text())['assets']['master-horse']
setup();obj=import_model(spec);bpy.context.view_layer.objects.active=obj;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
rest=np.fromfile(out/'rest.bin',dtype='<f4').reshape(-1,3);rest=rest[:,[0,2,1]];rest[:,1]*=-1
tree=KDTree(len(rest))
for i,co in enumerate(rest):tree.insert(co,i)
tree.balance();mapping=[tree.find(v.co)[1] for v in obj.data.vertices];assert max(tree.find(v.co)[2] for v in obj.data.vertices)<.001
gait=json.loads((out/'gait.json').read_text());is_rear=gait['mode']=='rear'
s,cam=studio(Vector((0,0,1.36 if is_rear else 1.04)),3.65 if is_rear or gait['mode'] in ('graze','drink') else 3.35,(3,-.12,.24),(480,360));s.cycles.samples=6;s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG'
if gait['mode']=='drink':
 target=gait['drinkTarget'];w=target['width'];d=target['depth'];z=-target['z'];y=target['y'];wall=.035;top=y+.035
 wood=bpy.data.materials.new('Trough timber');wood.diffuse_color=(.35,.19,.08,1)
 water=bpy.data.materials.new('Trough water');water.diffuse_color=(.14,.34,.38,1)
 def basin(x,y,z,w,d,h,material):
  bpy.ops.mesh.primitive_cube_add(size=1,location=(x,z,y));m=bpy.context.object;m.scale=(w,d,h);m.data.materials.append(material)
 basin(0,.026,z,w,d,.05,wood)
 for x in (-(w-wall)/2,(w-wall)/2):basin(x,top/2,z,wall,d,top,wood)
 for t in (z-(d-wall)/2,z+(d-wall)/2):basin(0,top/2,t,w,wall,top,wood)
 basin(0,y-.002,z,w-wall*2,d-wall*2,.004,water)

# Track marks move at the exact same travel speed (camera follows the horse).
mat=bpy.data.materials.new('Track marks');mat.diffuse_color=(.42,.47,.28,1);marks=[];gait=json.loads((out/'gait.json').read_text());stride=gait['stride'];frames=gait['frames']
for j in (range(-6,8) if stride else []):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(.48,j*stride,.002));m=bpy.context.object;m.scale=(.16,.025,.004);m.data.materials.append(mat);marks.append((m,j*stride))
for i in range(frames):
 p=np.fromfile(out/f'pose-{i}.bin',dtype='<f4').reshape(-1,3)[:,[0,2,1]];p[:,1]*=-1
 for v,k in zip(obj.data.vertices,mapping):v.co=p[k]
 obj.data.update()
 for mark,y in marks:mark.location.y=y+i/frames*stride
 s.render.filepath=str(out/f'frame-{i:02d}.png');bpy.ops.render.render(write_still=True)
