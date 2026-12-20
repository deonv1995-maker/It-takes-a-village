"""Derive independent skinned GLBs from the existing static art assets.
No modifications to original meshes/materials or to the benchmark renderer.
"""
import struct,json,hashlib
from pathlib import Path
import numpy as np
from animation_rig import Rig, rotations
from animation_attachment import attach_equipment
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'art/animation'

def read_glb(path):
    raw=path.read_bytes();magic,ver,size=struct.unpack_from('<4sII',raw)
    assert magic==b'glTF' and ver==2 and size==len(raw)
    n,kind=struct.unpack_from('<I4s',raw,12);assert kind==b'JSON'
    d=json.loads(raw[20:20+n]);length,kind=struct.unpack_from('<I4s',raw,20+n);assert kind==b'BIN\0'
    return d,bytearray(raw[28+n:28+n+length])
def accessor(d,buf,i):
    a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
    typ={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
    return np.frombuffer(buf,dtype=dtype,count=a['count']*typ,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,typ)
def encode(d,b):
    d['buffers'][0]['byteLength']=len(b)
    j=json.dumps(d,separators=(',',':')).encode();j+=b' '*((-len(j))%4);b+=b'\0'*((-len(b))%4)
    return struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
def source_spec(key, entry):
    pack=json.loads((ROOT/'art'/entry['pack']/'manifest.json').read_text())
    return pack[entry.get('group','assets')][entry.get('source',key)]

def derive(source,spec,family,clips,config,target,item=None,rig_factory=Rig,pose_fn=None):
    d,b=read_glb(source);rig=rig_factory(spec,family);p=d['meshes'][0]['primitives'][0];pos=accessor(d,b,p['attributes']['POSITION']).copy()
    def append(a,typ,component,target=None,bounds=False):
        while len(b)%4:b.append(0)
        off=len(b);data=a.tobytes();b.extend(data);v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
        if target:v['target']=target
        d['bufferViews'].append(v);acc={'bufferView':len(d['bufferViews'])-1,'componentType':component,'count':len(a),'type':typ}
        if bounds:acc.update(min=[float(a.min())],max=[float(a.max())])
        d['accessors'].append(acc);return len(d['accessors'])-1
    if hasattr(rig,'set_surface_uv'):rig.set_surface_uv(accessor(d,b,p['attributes']['TEXCOORD_0']).copy())
    if hasattr(rig,'set_surface_colors'):rig.set_surface_colors(accessor(d,b,p['attributes']['COLOR_0']).copy())
    joints,weights=rig.weights(pos,accessor(d,b,p['indices']).reshape(-1,3));p['attributes']['JOINTS_0']=append(joints,'VEC4',5123,34962);p['attributes']['WEIGHTS_0']=append(weights,'VEC4',5126,34962)
    nodes=d['nodes'];bind=[]
    for name,parent,h,_ in rig.bones:
        ph=rig.bones[rig.lookup[parent]][2] if parent else np.zeros(3)
        nodes.append({'name':name,'translation':(h-ph).tolist()})
        m=np.eye(4,dtype='<f4');m[:3,3]=-h;bind.append(m.T.flatten())
    for name,parent,_,_ in rig.bones:
        if parent:nodes[1+rig.lookup[parent]].setdefault('children',[]).append(1+rig.lookup[name])
    d['skins']=[{'name':family,'skeleton':1,'joints':list(range(1,len(nodes))),'inverseBindMatrices':append(np.array(bind,dtype='<f4'),'MAT4',5126)}]
    nodes[0]['skin']=0;d['scenes'][0]['nodes']=[0,1]
    clearance=rig.motion_clearance(pos) if hasattr(rig,'motion_clearance') else None
    if clearance is not None:
        offset_accessor=append(clearance.astype('<f4'),'VEC3',5126,34962)
        d['accessors'][offset_accessor].update(min=clearance.min(0).tolist(),max=clearance.max(0).tolist())
        p['targets']=[{'POSITION':offset_accessor}]
        d['meshes'][0]['weights']=[0.]
        d['meshes'][0]['extras']={'targetNames':['Apron motion clearance']}
    d['animations']=[]
    for clip in clips:
        duration=config['clips'][clip]['seconds'];count=config['samplesPerCycle'];times=np.linspace(0,duration,count+1,dtype='<f4')
        ta=append(times,'SCALAR',5126,bounds=True);poses=[pose_fn(rig,clip,i/count) if pose_fn else (rotations(rig,clip,i/count),{}) for i in range(count+1)];frames=[f[0] for f in poses]
        channels=[];samplers=[]
        for name in rig.lookup:
            if not any(name in f for f in frames):continue
            q=np.array([f.get(name,[0,0,0,1]) for f in frames],dtype='<f4');q[-1]=q[0]
            samplers.append({'input':ta,'output':append(q,'VEC4',5126),'interpolation':'LINEAR'})
            channels.append({'sampler':len(samplers)-1,'target':{'node':1+rig.lookup[name],'path':'rotation'}})
        for name in rig.lookup:
            if not any(name in f[1] for f in poses):continue
            rest=nodes[1+rig.lookup[name]]['translation']
            values=np.array([f[1].get(name,rest) for f in poses],dtype='<f4');values[-1]=values[0]
            samplers.append({'input':ta,'output':append(values,'VEC3',5126),'interpolation':'LINEAR'})
            channels.append({'sampler':len(samplers)-1,'target':{'node':1+rig.lookup[name],'path':'translation'}})
        if clearance is not None:
            value=np.full((count+1,),1. if clip=='walk' else 0.,dtype='<f4')
            samplers.append({'input':ta,'output':append(value,'SCALAR',5126),'interpolation':'LINEAR'})
            channels.append({'sampler':len(samplers)-1,'target':{'node':0,'path':'weights'}})
        d['animations'].append({'name':clip,'channels':channels,'samplers':samplers,'extras':{'loop':True,'inPlace':True}})
    if item:
        attach_equipment(d,b,read_glb(ROOT/item['model']['path']),rig,item)
    d['asset']['generator']='ITAV Animation Foundation 01'
    target.write_bytes(encode(d,b));return {'path':str(target.relative_to(ROOT)),'source':str(source.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size,'jointCount':len(rig.bones),'triangles':spec['lods'][int(target.stem[-1])]['triangles']}
def main():
    recipe=json.loads((OUT/'recipes.json').read_text());(OUT/'models').mkdir(exist_ok=True)
    equipment=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets']
    m={'version':recipe['version'],'previewFrames':recipe['previewFrames'],'fps':recipe['fps'],'unit':'metres','axes':{'up':'+Y','forward':'+Z'},'clips':recipe['clips'],'assets':{}}
    for key,v in recipe['assets'].items():
        spec=source_spec(key,v)
        item=equipment[v['tool']] if v.get('tool') else None
        lods=[derive(ROOT/l['path'],spec,v['rig'],v['clips'],recipe,OUT/'models'/f'{key}-lod{i}.glb',item) for i,l in enumerate(spec['lods'])]
        m['assets'][key]={**v,'label':spec['label'],'height':spec['height'],'bounds':spec['bounds'],'lods':lods}
        if item:
            m['assets'][key].update(label=item['label'],toolTriangles=item['model']['triangles'],
                                    grip=item['grip'],side=spec['side'])
        print(key,lods[0]['jointCount'],'joints',len(v['clips']),'clips',flush=True)
    (OUT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
if __name__=='__main__':main()
