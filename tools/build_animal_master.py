"""Alpha 11F.6 static animal pack. Reuses approved equine mesh preparation rules.
Run Blender with --python tools/build_animal_master.py [-- animal-id ...].
Source meshes are individually CC0; see generated manifest. Not rig-ready topology.
"""
import sys,json,struct,hashlib,math,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from asset_geometry import Mesh
from gltf_asset import write_glb
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'art/animal-master'
def source_info(source):
    raw=source.read_bytes(); n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
    assert raw[:4]==b'glTF'
    assert len(doc['meshes'])==len(doc['materials'])==1
    p=doc['meshes'][0]['primitives'][0]
    assert len(doc['meshes'][0]['primitives'])==1 and p.get('mode',4)==4
    img=doc['images'][doc['textures'][doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
    bv=doc['bufferViews'][img['bufferView']]
    tex=raw[28+n+bv.get('byteOffset',0):28+n+bv.get('byteOffset',0)+bv['byteLength']]
    return doc,tex,img['mimeType'],hashlib.sha256(raw).hexdigest(),doc['accessors'][p['indices']]['count']//3
def smooth_ramp(value, start, end):
    t=max(0.,min(1.,(value-start)/(end-start)))
    return t*t*(3.-2.*t)

def refine_doe_head(v):
    """Local anatomical correction in normalized Blender coordinates (metres).
    Longer tapered cervid rostrum; no displacement at the eye or neck.
    Keep both LODs, coat UVs, ears and standing height consistent.
    """
    x,y,z=v.co
    muzzle=smooth_ramp(-y,.55,.685)*smooth_ramp(z,1.10,1.18)*(1-smooth_ramp(z,1.31,1.37))
    v.co.y=y-.088*muzzle
    v.co.z=z-.027*muzzle
    v.co.x=x*(1-.12*muzzle)

def build(key,config,prior):
    slug=config['slug'];source=OUT/'source'/f'{slug}.glb'
    doc,rawtex,mime,sha,triangles=source_info(source)
    tex=OUT/'textures'/f'{key}-coat.jpg';tex.parent.mkdir(exist_ok=True)
    # Pixel dimensions are capped independently of geometry. Blender's image
    # conversion preserves the source UV atlas orientation and sRGB color.
    tmp=OUT/'textures'/f'.{key}-raw.{mime.split("/")[-1]}'
    tmp.write_bytes(rawtex)
    im=bpy.data.images.load(str(tmp),check_existing=False)
    w,h=im.size;limit=512 if prior['height']<.9 else 1024
    factor=min(1,limit/max(w,h))
    if factor<1:im.scale(max(1,round(w*factor)),max(1,round(h*factor)))
    im.file_format='JPEG';im.filepath_raw=str(tex);im.save();bpy.data.images.remove(im);tmp.unlink()
    lods=[];bounds=None
    # Same scale and root for both independent LODs.
    for lod,target in enumerate((config['near'],config['far'])):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(source),merge_vertices=True)
        objs=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(objs)==1
        obj=objs[0];bpy.context.view_layer.objects.active=obj
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        xyz=np.array([v.co[:] for v in obj.data.vertices]);lo,hi=xyz.min(0),xyz.max(0)
        scale=config.get('height',prior['height'])/(hi[2]-lo[2])
        for v in obj.data.vertices:
            v.co.x=(v.co.x-(hi[0]+lo[0])/2)*scale*config['forward']
            v.co.y=(v.co.y-(hi[1]+lo[1])/2)*scale*config['forward']
            v.co.z=(v.co.z-lo[2])*scale
            if config.get('refinement')=='cervid-muzzle-v1':refine_doe_head(v)
        obj.data.update();obj.data.calc_loop_triangles();num=len(obj.data.loop_triangles)
        modifier=obj.modifiers.new('Independent mobile LOD','DECIMATE');modifier.ratio=min(1,target/num)
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        for poly in obj.data.polygons:poly.use_smooth=True
        obj.data.update();obj.data.calc_loop_triangles()
        m=Mesh();seen={};uvs=obj.data.uv_layers.active.data
        for tri in obj.data.loop_triangles:
            ids=[]
            for loopid in tri.loops:
                li=obj.data.loops[loopid];v=obj.data.vertices[li.vertex_index];uv=uvs[loopid].uv
                keyv=(li.vertex_index,round(uv.x,7),round(uv.y,7))
                if keyv not in seen:
                    p=np.array([v.co.x,v.co.z,-v.co.y]);normal=np.array([v.normal.x,v.normal.z,-v.normal.y])
                    seen[keyv]=m.vert(p,normal,[uv.x,1-uv.y],[1,1,1])
                ids.append(seen[keyv])
            m.tri(*ids)
        xyz=np.array(m.p);low=xyz.min(0);high=xyz.max(0)
        assert abs(low[1])<.02 and abs(high[1]-prior['height'])<.04
        if lod==0:bounds={'min':low.tolist(),'max':high.tolist()}
        data=write_glb(OUT/'models'/f'{key}-lod{lod}.glb',[m],[{'name':key+' coat','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.85}}],[(key+'-coat',tex,'image/jpeg')],[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV '+config.get('introduced','11F.6')+' CC0 static animal',key,ROOT)
        data['lod']=lod;assert 0<data['triangles']<=target+4 and data['triangles']>min(target,triangles)*.88
        lods.append(data)
    lo,hi=bounds['min'],bounds['max']
    # Retain gameplay identity and habitat metadata, remove old mesh anchors.
    a=copy.deepcopy(prior)
    a.update(description='Textured CC0 static candidate. '+config.get('note',''),bounds=bounds,width=hi[0]-lo[0],depth=hi[2]-lo[2],height=hi[1]-lo[1],colliders=[],floorHeight=0,anchors={},model=lods[0],lods=lods,source={'provider':'Mint','license':'CC0-1.0','url':f'https://mint.gg/free-3d-models/{slug}','filename':source.name,'sha256':sha,'triangles':triangles,'note':config.get('note','')})
    for remove in ('anatomyPass','surfacePass'):a.pop(remove,None)
    print('READY',key,triangles,[x['triangles'] for x in lods],flush=True)
    return a
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];orig=json.loads((OUT/'base-identities.json').read_text())
    config=json.loads((OUT/'sources.json').read_text()); assets={}
    oldfile=OUT/'manifest.json'
    if oldfile.exists():assets=json.loads(oldfile.read_text())['assets']
    for key,c in config.items():
        if args and key not in args:continue
        assets[key]=build(key,c,orig[key])
        oldfile.write_text(json.dumps({'version':'11F.8','assets':assets},indent=2)+'\n')
    # The approved horse is retained as exactly the previous release, not decimated again.
    horse=json.loads((ROOT/'art/equine-master/manifest.json').read_text())['assets']['master-horse']; horse['label']=orig['horse']['label'];horse['source']=json.loads((ROOT/'art/equine-master/manifest.json').read_text())['source'];assets['horse']=horse
    oldfile.write_text(json.dumps({'version':'11F.8','assets':assets},indent=2)+'\n')
