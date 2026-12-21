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
