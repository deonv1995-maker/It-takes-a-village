"""Shared deterministic animal pack export, model budget checks and metadata."""
import math
import numpy as np
from PIL import Image
from pathlib import Path
from gltf_asset import write_glb
from surface_atlas import make_atlas
from anatomy import fuse_body, fuse_regions
ROOT=Path(__file__).resolve().parents[1]
def make_fur_texture(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    # One seamless neutral micro-fur surface, shared across all silhouettes.
    n=128; y,x=np.mgrid[0:n,0:n];x=x/n*math.tau;y=y/n*math.tau
    fur=241+3*np.sin(x*19+y*3)+3*np.cos(x*31-y*4)+2*np.cos(x*11+y*13)+3*np.sin(x*4+y*7)
    Image.fromarray(np.repeat(fur.clip(0,255).astype('uint8')[:,:,None],3,axis=2)).save(path,quality=92,subsampling=0)

def build_models(out,recipes,builders,texture,kind,generator,material,triangle_budget,*,grounded=True,texture_name="wildlife-fur-v1",min_height=.25):
    for d in ('models','previews'):(out/d).mkdir(parents=True,exist_ok=True)
    assert recipes['models'].keys()==builders.keys()
    assets={}
    atlas=make_atlas() if any(v.get("surfacePass") for v in recipes["models"].values()) else None
    for key,spec in recipes['models'].items():
        lods=[];bounds=None;anchors=None
        new_texture=atlas if spec.get('surfacePass') else texture
        for lod in range(2):
            a=builders[key](lod);assert bool(a.surface)==bool(spec.get('surfacePass'))
            topology=fuse_body(a,spec['anatomyPass'],lod) if spec.get('anatomyPass') else None
            regional=fuse_regions(a,spec['bodyPass'],lod) if spec.get('bodyPass') else None
            m=a.mesh;scale=spec.get("scale",1);p=np.array(m.p)*scale;ground=p[:,1].min() if grounded else 0;p[:,1]-=ground
            m.p=p.tolist();pmin,pmax=p.min(axis=0),p.max(axis=0)
            assert np.isfinite(p).all() and np.isfinite(m.n).all()
            assert np.all(np.linalg.norm(m.n,axis=1)>.98)
            assert np.min(m.i)>=0 and np.max(m.i)<len(p)
            assert pmax[1]-pmin[1]>min_height
            if lod==0:
                bounds={'min':pmin.round(6).tolist(),'max':pmax.round(6).tolist()}
                anchors={k:[round(v*scale-(ground if i==1 else 0),6) for i,v in enumerate(q)] for k,q in a.anchors.items()}
            model=write_glb(out/'models'/f'{key}-lod{lod}.glb',[m],[{'name':material,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.89}}],[('character-surface-atlas-v1' if spec.get('surfacePass') else texture_name,new_texture,'image/jpeg')],[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],generator,key,ROOT)
            model['lod']=lod
            if topology:model['anatomy']=topology
            if regional:model['anatomyRegions']=regional
            lods.append(model)
            print(key,lod,model['triangles'],model['bytes'])
        assert lods[0]['triangles']<=triangle_budget and lods[1]['triangles']<lods[0]['triangles']*.72
        assert all(all(bounds['min'][i]-.05<=a[i]<=bounds['max'][i]+.05 for i in range(3)) for a in anchors.values())
        lo,hi=bounds['min'],bounds['max']
        assets[key]={**spec,'kind':kind,'width':round(2*max(abs(lo[0]),abs(hi[0])),4),'depth':round(2*max(abs(lo[2]),abs(hi[2])),4),'height':round(hi[1]-lo[1],4),'bounds':bounds,'colliders':[],'floorHeight':0,'anchors':anchors,'model':lods[0],'lods':lods}
    return assets
