"""Build two deterministic static LOD variants and a semantic wildlife catalogue."""
import json,math
import numpy as np
from PIL import Image
from pathlib import Path
from gltf_asset import write_glb
from wildlife_geometry import BUILDERS
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/wildlife'
def main():
    for d in ('models','textures','previews'):(OUT/d).mkdir(parents=True,exist_ok=True)
    # One seamless neutral micro-fur surface, shared across all silhouettes.
    n=128; y,x=np.mgrid[0:n,0:n];x=x/n*math.tau;y=y/n*math.tau
    fur=241+3*np.sin(x*19+y*3)+3*np.cos(x*31-y*4)+2*np.cos(x*11+y*13)+3*np.sin(x*4+y*7)
    Image.fromarray(np.repeat(fur.clip(0,255).astype('uint8')[:,:,None],3,axis=2)).save(OUT/'textures/fur.jpg',quality=92,subsampling=0)
    recipes=json.loads((OUT/'recipes.json').read_text());assets={}
    assert recipes['models'].keys()==BUILDERS.keys()
    for key,spec in recipes['models'].items():
        lods=[];bounds=None;anchors=None
        for lod in range(2):
            a=BUILDERS[key](lod);m=a.mesh;scale=spec.get("scale",1);p=np.array(m.p)*scale;ground=p[:,1].min();p[:,1]-=ground
            m.p=p.tolist();pmin,pmax=p.min(axis=0),p.max(axis=0)
            assert np.isfinite(p).all() and np.isfinite(m.n).all()
            assert np.all(np.linalg.norm(m.n,axis=1)>.98)
            assert np.min(m.i)>=0 and np.max(m.i)<len(p)
            assert pmax[1]>.25
            if lod==0:
                bounds={'min':pmin.round(6).tolist(),'max':pmax.round(6).tolist()}
                anchors={k:[round(v*scale-(ground if i==1 else 0),6) for i,v in enumerate(q)] for k,q in a.anchors.items()}
            model=write_glb(OUT/'models'/f'{key}-lod{lod}.glb',[m],[{'name':'Woodland fur and markings','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.89}}],[('wildlife-fur-v1',OUT/'textures/fur.jpg','image/jpeg')],[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV Wildlife Pack 01',key,ROOT)
            model['lod']=lod;lods.append(model)
            print(key,lod,model['triangles'],model['bytes'])
        assert lods[0]['triangles']<=4400 and lods[1]['triangles']<lods[0]['triangles']*.72
        assert all(all(bounds['min'][i]-.05<=a[i]<=bounds['max'][i]+.05 for i in range(3)) for a in anchors.values())
        lo,hi=bounds['min'],bounds['max']
        assets[key]={**spec,'kind':'wildlife','width':round(2*max(abs(lo[0]),abs(hi[0])),4),'depth':round(2*max(abs(lo[2]),abs(hi[2])),4),'height':round(hi[1],4),'bounds':bounds,'colliders':[],'floorHeight':0,'anchors':anchors,'model':lods[0],'lods':lods}
    yard=recipes['yard'];layout=[];landmarks={'lane':{'label':'Meadow approach','x':0,'z':yard['spawnZ'],'yaw':0}}
    for plot in yard['plots']:
        x,z=plot['x'],plot['z'];side=1 if x<0 else -1
        for j,(key,dx,dz,yaw) in enumerate(plot['animals']):
            layout.append({'id':plot['id']+'-'+str(j+1),'asset':key,'x':round(x+dx,3),'z':round(z+dz,3),'yaw':yaw,'grounding':False})
        # Look towards the posed wildlife from the lane; yaw 0 looks towards -Z.
        distance=2.15 if plot['id'] in ('hare','badger') else 3.25
        height=assets[plot['animals'][0][0]]['height']
        landmarks[plot['id']]={'label':plot['label'],'x':round(x+side*distance,3),'z':z,'yaw':-side*math.pi/2,'pitch':round(math.atan2(height*.52-1.7,distance),5)}
    assert set(assets)=={x['asset'] for x in layout}
    manifest={'version':1,'unit':'metres','axes':{'up':'+Y','forward':'+Z','ground':'XZ'},'pose':'static-alert','assets':assets,'layout':layout,'landmarks':landmarks,'grade':yard['grade'],'spawnZ':yard['spawnZ'],'lodDistance':yard['lodDistance']}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
