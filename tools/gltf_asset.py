"""Shared byte-stable GLB packaging for authored game assets."""
import struct,json,hashlib

def write_glb(path, meshes, materials, image_specs, samplers, texture_defs, generator, node_name, root):
 assert all(len(m.p)<65536 for m in meshes), 'Mesh exceeds 16-bit index limit'
 binbuf=bytearray();views=[];acc=[]
 def blob(data,target=None):
  while len(binbuf)%4:binbuf.append(0)
  off=len(binbuf);binbuf.extend(data);v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
  if target:v['target']=target
  views.append(v);return len(views)-1
 def accessor(a,typ,component,target):
  v=blob(a.tobytes(),target);d={'bufferView':v,'componentType':component,'count':len(a),'type':typ}
  if typ=='VEC3' and target==34962:d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  acc.append(d);return len(acc)-1
 primitives=[]
 for m,mat in zip(meshes,range(len(meshes))):
  p,n,uv,c,idx=m.arrays()
  primitives.append({'attributes':{'POSITION':accessor(p,'VEC3',5126,34962),'NORMAL':accessor(n,'VEC3',5126,34962),'TEXCOORD_0':accessor(uv,'VEC2',5126,34962),'COLOR_0':accessor(c,'VEC3',5126,34962)},'indices':accessor(idx,'SCALAR',5123,34963),'material':mat,'mode':4})
 imgs=[]
 for image_name, image_path, mime in image_specs:
  raw=image_path.read_bytes();imgs.append({'bufferView':blob(raw),'mimeType':mime,'name':image_name})
 d={'asset':{'version':'2.0','generator':generator},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':node_name}],'meshes':[{'primitives':primitives}],'materials':materials,'textures':texture_defs,'samplers':samplers,'images':imgs,'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(binbuf)}]}
 j=json.dumps(d,separators=(',',':')).encode();j+=b' '*((-len(j))%4);binbuf+=b'\0'*((-len(binbuf))%4)
 data=struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(binbuf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(binbuf),b'BIN\0')+binbuf
 path.write_bytes(data)
 return {'path':str(path.relative_to(root)),'triangles':sum(len(m.i)//3 for m in meshes),'vertices':sum(len(m.p) for m in meshes),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
