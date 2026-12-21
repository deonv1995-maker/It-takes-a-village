"""Create renderer-compatible static LODs from the CC0 Mint bay horse.
Run: blender -b -t 4 --python tools/build_equine_master.py
The retained source GLB is unmodified. LODs are decimated, not rig-ready topology.
"""
import sys, json, struct, hashlib, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from asset_geometry import Mesh
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/equine-master'
SRC=OUT/'source/mint-bay-horse.glb'
def main():
    raw=SRC.read_bytes(); n=struct.unpack_from('<I',raw,12)[0]; doc=json.loads(raw[20:20+n])
    img=doc['images'][doc['textures'][doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
    bv=doc['bufferViews'][img['bufferView']]
    tex=OUT/'textures'/'mint-bay-coat.jpg';tex.write_bytes(raw[28+n+bv.get('byteOffset',0):28+n+bv.get('byteOffset',0)+bv['byteLength']])
    assert raw[:4]==b'glTF' and img['mimeType']=='image/jpeg'
    lods=[];bounds=None
    for lod,target in enumerate([12000,4000]):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(SRC),merge_vertices=True)
        obj=[o for o in bpy.context.selected_objects if o.type=='MESH'][0]
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        xyz=np.array([v.co[:] for v in obj.data.vertices])
        lo=xyz.min(axis=0);hi=xyz.max(axis=0)
        scale=2.08/(hi[2]-lo[2])
        for v in obj.data.vertices:
            v.co.x=(v.co.x-(hi[0]+lo[0])/2)*scale
            v.co.y=(v.co.y-(hi[1]+lo[1])/2)*scale
            v.co.z=(v.co.z-lo[2])*scale
        obj.data.update()
        obj.data.calc_loop_triangles(); num=len(obj.data.loop_triangles)
        modifier=obj.modifiers.new('Independent mobile LOD','DECIMATE');modifier.ratio=target/num
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        for poly in obj.data.polygons:poly.use_smooth=True
        obj.data.update();obj.data.calc_loop_triangles()
        m=Mesh(); seen={};uvs=obj.data.uv_layers.active.data
        for tri in obj.data.loop_triangles:
            ids=[]
            for loopid in tri.loops:
                li=obj.data.loops[loopid];v=obj.data.vertices[li.vertex_index];uv=uvs[loopid].uv
                key=(li.vertex_index,round(uv.x,7),round(uv.y,7))
                if key not in seen:
                    p=np.array([v.co.x,v.co.z,-v.co.y]);normal=np.array([v.normal.x,v.normal.z,-v.normal.y])
                    seen[key]=m.vert(p,normal,[uv.x,1-uv.y],[1,1,1])
                ids.append(seen[key])
            m.tri(*ids)
        xyz=np.array(m.p); low=xyz.min(0); high=xyz.max(0)
        assert high[1]-low[1]>2.0 and abs(low[1])<.01
        if lod==0:bounds={'min':low.tolist(),'max':high.tolist()}
        data=write_glb(OUT/'models'/f'master-horse-lod{lod}.glb',[m],[{'name':'Bay coat','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.85}}],[('mint-bay-coat',tex,'image/jpeg')],[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV 11F.5 CC0 candidate LOD','master-horse',ROOT);data['lod']=lod
        assert data['triangles']<=target and data['triangles']>target*.9
        lods.append(data);print('LOD',lod,data,flush=True)
    lo,hi=bounds['min'],bounds['max']
    asset={'label':'Bay horse · CC0 candidate','species':'horse','kind':'livestock','description':'Imported CC0 candidate, normalized and reduced for static mobile review. Not yet rigged.','bounds':bounds,'width':hi[0]-lo[0],'depth':hi[2]-lo[2],'height':hi[1]-lo[1],'colliders':[],'floorHeight':0,'anchors':{},'model':lods[0],'lods':lods}
    (OUT/'manifest.json').write_text(json.dumps({'version':'11F.5','source':{'name':'Mint Bay Horse','license':'CC0-1.0','url':'https://mint.gg/free-3d-models/bay-horse','sha256':hashlib.sha256(raw).hexdigest(),'triangles':19526},'assets':{'master-horse':asset}},indent=2)+'\n')
if __name__=='__main__':main()
