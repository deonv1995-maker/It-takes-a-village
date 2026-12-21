"""Render static model/skeleton overlays from the exact browser rig evaluator."""
from pathlib import Path
import sys,json
import bpy,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from animal_preview import ROOT,setup,import_model,studio
out=Path(sys.argv[sys.argv.index('--')+1]);target=Path(sys.argv[sys.argv.index('--')+2])
spec=json.loads((ROOT/'art/equine-master/manifest.json').read_text())['assets']['master-horse']
setup();obj=import_model(spec);bpy.context.view_layer.objects.active=obj;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
rest=np.fromfile(out/'rest.bin',dtype='<f4').reshape(-1,3);rest=rest[:,[0,2,1]];rest[:,1]*=-1
tree=KDTree(len(rest))
for i,co in enumerate(rest):tree.insert(co,i)
tree.balance();mapping=[tree.find(v.co)[1] for v in obj.data.vertices];assert max(tree.find(v.co)[2] for v in obj.data.vertices)<.001
s,cam=studio(Vector((0,0,1.02)),3.25,(3,-.12,.24),(600,450));s.cycles.samples=8;s.cycles.use_denoising=False
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=88
groups={'body':(.9,.78,.43,1),'fore':(.2,.66,.9,1),'hind':(.83,.43,.17,1),'neck':(.56,.87,.37,1),'head':(.96,.85,.7,1),'tail':(.78,.65,.94,1)}
materials={}
for g,c in groups.items():
 m=bpy.data.materials.new(g);m.diffuse_color=c;materials[g]=m
def v(p):return Vector((p[0],-p[2],p[1]))
def line(a,b,r,m):
 d=b-a
 if d.length<.0001:return None
 bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=r,depth=d.length,location=(a+b)/2)
 o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def joint(p,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6,radius=r,location=p)
 o=bpy.context.object;o.data.materials.append(m);return o
for mode in ['rest','fore','hind','graze','drink','jaw']:
 p=np.fromfile(out/(mode+'.bin'),dtype='<f4').reshape(-1,3)[:,[0,2,1]];p[:,1]*=-1
 for vert,k in zip(obj.data.vertices,mapping):vert.co=p[k]
 obj.data.update();obj.hide_render=False
 s.render.filepath=str(target/(mode+'-model.jpg'));bpy.ops.render.render(write_still=True)
 # Draw skeletal axes offset toward side camera for overlay readability.
 # True skeleton-only render uses unshifted coordinates.
 joints=json.loads((out/(mode+'.json')).read_text());pieces=[]
 for j in joints:
  a,b=v(j['a']),v(j['b']);m=materials[j['group']]
  pieces.extend([line(a,b,.012,m),joint(a,.022,m),joint(b,.018,m)])
 obj.hide_render=True
 s.render.filepath=str(target/(mode+'-skeleton.jpg'));bpy.ops.render.render(write_still=True)
 obj.hide_render=False
 for o in pieces:
  if o:o.location.x+=.38
 s.render.filepath=str(target/(mode+'-overlay.jpg'));bpy.ops.render.render(write_still=True)
 for o in pieces:
  if o:bpy.data.objects.remove(o,do_unlink=True)
