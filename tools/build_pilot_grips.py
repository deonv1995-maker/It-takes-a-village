"""Build isolated Alpha 11E.5a grip studies from committed 11E.4 sources."""
import copy,hashlib,json
import numpy as np
from scipy.spatial.transform import Rotation
from build_animation import ROOT,derive,read_glb,encode
from pilot_hand import PilotHandRig
from pilot_grip import solve
OUT=ROOT/'art/character-pilot-grips'
OLD=ROOT/'art/character-pilot-hands'
CFG={'samplesPerCycle':24,'clips':{'carry':{'seconds':1.2,'loop':True}}}
RECIPES={'man-axe':('pilot-man','stone-axe','R',None),'woman-torch':('pilot-woman','unlit-torch','L',None),'man-hammer':('pilot-man','hammer','R',None),'woman-shovel':('pilot-woman','shovel','R',.29),'man-shovel':('pilot-man','shovel','R',.29)}

def merge(a,b):
    """Append a second hand's self-contained glTF, preserving skin and animation indices."""
    d,raw=a; s,buf=b
    keys=('bufferViews','accessors','images','samplers','textures','materials','meshes','nodes','skins')
    off={k:len(d[k]) for k in keys}
    raw.extend(bytes(-len(raw)%4));base=len(raw);raw.extend(buf)
    for v in s['bufferViews']:v['byteOffset']=base+v.get('byteOffset',0)
    for v in s['accessors']:v['bufferView']+=off['bufferViews']
    for v in s['images']:v['bufferView']+=off['bufferViews']
    for v in s['textures']:v['source']+=off['images'];v['sampler']+=off['samplers']
    for v in s['materials']:v['pbrMetallicRoughness']['baseColorTexture']['index']+=off['textures']
    for mesh in s['meshes']:
        for p in mesh['primitives']:
            p['material']+=off['materials'];p['indices']+=off['accessors']
            p['attributes']={k:i+off['accessors'] for k,i in p['attributes'].items()}
    for v in s['nodes']:
        for k,t in [('mesh','meshes'),('skin','skins')]:
            if k in v:v[k]+=off[t]
        if 'children' in v:v['children']=[i+off['nodes'] for i in v['children']]
        v['name']='support/'+v.get('name','node')
    for v in s['skins']:
        v['skeleton']+=off['nodes'];v['joints']=[i+off['nodes'] for i in v['joints']]
        v['inverseBindMatrices']+=off['accessors']
    for k in keys:d[k].extend(s[k])
    for clip in s['animations']:
        target=next(x for x in d['animations'] if x['name']==clip['name'])
        start=len(target['samplers'])
        for v in clip['samplers']:v['input']+=off['accessors'];v['output']+=off['accessors']
        for v in clip['channels']:v['sampler']+=start;v['target']['node']+=off['nodes']
        target['samplers'].extend(clip['samplers']);target['channels'].extend(clip['channels'])
    return [i+off['nodes'] for i in s['scenes'][0]['nodes']]

def carry_root(doc,raw,children):
    root=len(doc['nodes']);doc['nodes'].append({'name':'viewmodel/carry','children':children})
    doc['scenes'][0]['nodes']=[root]
    clip=doc['animations'][0];ta=clip['samplers'][0]['input']
    t=np.linspace(0,2*np.pi,25);rot=Rotation.from_rotvec(np.column_stack([np.sin(t)*.025,np.sin(t)*.018,np.zeros(len(t))])).as_quat().astype('<f4')
    rot[-1]=rot[0];raw.extend(bytes(-len(raw)%4));off=len(raw);raw.extend(rot.tobytes())
    doc['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':rot.nbytes})
    doc['accessors'].append({'bufferView':len(doc['bufferViews'])-1,'componentType':5126,'count':len(rot),'type':'VEC4'})
    clip['channels'].append({'sampler':len(clip['samplers']),'target':{'node':root,'path':'rotation'}})
    clip['samplers'].append({'input':ta,'output':len(doc['accessors'])-1,'interpolation':'LINEAR'})

def build():
    old=json.loads((OLD/'manifest.json').read_text())['assets'];equipment=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets']
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    (OUT/'previews').mkdir(exist_ok=True)
    manifest={'version':'11E.5a','fps':24,'previewFrames':12,'unit':'metres','clips':CFG['clips'],'assets':{}}
    for key,(character,tool,side,spacing) in RECIPES.items():
        item=equipment[tool];station=item['grip']['position'][0];studies=[]
        for hand,x in [(side,station)]+([('L',station+spacing)] if spacing else []):
            source_spec=copy.deepcopy(old[character+'-'+hand.lower()]);source=ROOT/source_spec['sourceGeometry']['path']
            source_spec['lods']=[source_spec['sourceGeometry']]
            pose,pivot,metrics,center,actual,tool_rotation=solve(source,source_spec,item,x,hand,roll=45 if studies else 0)
            source_spec['anchors']['grip']=pivot.tolist()
            temp=OUT/'models'/f'.{key}-{hand}-lod0.glb'
            lod=derive(source,source_spec,'first-person',['carry'],CFG,temp,item=item if not studies else None,rig_factory=PilotHandRig,pose_fn=lambda *_:(pose,{}))
            d,b=read_glb(temp);temp.unlink()
            if not studies:
                node=next(n for n in d['nodes'] if n.get('mesh')==1)
                node['rotation']=Rotation.from_matrix(tool_rotation).as_quat().tolist()
                node['translation']=(-tool_rotation@np.array(item['grip']['position'])).tolist()
            studies.append((d,b,{'side':hand,'source':str(source.relative_to(ROOT)),'triangles':lod['triangles'],'center':center.tolist(),'station':actual.tolist(),'pivot':pivot.tolist(),'metrics':metrics,'toolRotation':tool_rotation.tolist()}))
        d,b,primary=studies[0];roots=d['scenes'][0]['nodes'].copy()
        if spacing:
            sd,sb,support=studies[1]
            # Both hands use the same tool-frame shaft measurements. The support
            # assembly is placed directly on the second station, not on a second tool.
            primaryR=np.array(primary['toolRotation']);supportR=np.array(support['toolRotation'])
            orient=primaryR@supportR.T
            offset=np.array(primary['center'])+primaryR@(np.array(support['station'])-np.array(primary['station']))-orient@np.array(support['center'])
            extra=merge((d,b),(sd,sb))
            group=len(d['nodes']);d['nodes'].append({'name':'support/shaft-station','translation':offset.tolist(),'rotation':Rotation.from_matrix(orient).as_quat().tolist(),'children':extra});roots.append(group)
            support['offset']=offset.tolist();support['orientation']=orient.tolist()
        carry_root(d,b,roots)
        # A separate camera-space mount positions the rig as held by a player.
        # Camera is at the origin, looking down -Z with Y up. The grip axis
        # points toward the working end, and the arm approaches from below.
        local_x=np.array(primary['toolRotation'])[:,0]
        if spacing:
            axis=np.array([-.73,.36,-.58]);direction=np.array([-.28,.36,-.89]);at=np.array([.19,-.24,-.54])
        elif tool=='unlit-torch':
            axis=np.array([-.43,.88,.18]);direction=np.array([.40,.42,-.82]);at=np.array([-.18,-.20,-.63])
        else:
            axis=np.array([.43,.88,.18]);direction=np.array([-.40,.42,-.82]);at=np.array([.18,-.20,-.63])
        x=axis/np.linalg.norm(axis)
        z=direction-x*np.dot(direction,x);z/=np.linalg.norm(z)
        y=np.cross(z,x)
        local_z=np.array([0.,0.,1.])-local_x*local_x[2];local_z/=np.linalg.norm(local_z)
        local_y=np.cross(local_z,local_x)
        R=np.column_stack([x,y,z])@np.column_stack([local_x,local_y,local_z]).T
        translation=at-R@np.array(primary['center'])
        mount=len(d['nodes']);d['nodes'].append({'name':'viewmodel/camera-mount','rotation':Rotation.from_matrix(R).as_quat().tolist(),'translation':translation.tolist(),'children':d['scenes'][0]['nodes']})
        d['scenes'][0]['nodes']=[mount]
        d['asset']['generator']='ITAV 11E.5a ergonomic carry review'
        target=OUT/'models'/f'{key}-lod0.glb';target.write_bytes(encode(d,b))
        hands=[s[2] for s in studies]
        manifest['assets'][key]={'label':character.split('-')[-1].title()+' · '+item['label']+(' · two hands' if spacing else ''),'pack':'hands','side':side,'tool':tool,'clips':['carry'],'hands':hands,'mount':{'rotation':R.tolist(),'translation':translation.tolist(),'grip':at.tolist(),'axis':x.tolist()},'lods':[{'path':str(target.relative_to(ROOT)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'triangles':sum(x['triangles'] for x in hands),'jointCount':18*len(hands)}]}
        print(key,[[round(v['closestMetres']*1000,1) for v in x['metrics'].values()] for x in hands],flush=True)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':build()
