"""Build original exterior art props, using existing GLB/material infrastructure."""
import json
from pathlib import Path
from outdoor_geometry import build_outdoor
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/outdoor'
ARCH=ROOT/'art/architecture'
def main():
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    recipe=json.loads((OUT/'recipes.json').read_text())
    arch=json.loads((ARCH/'manifest.json').read_text())['buildings']
    assets={}
    for key,spec in recipe['assets'].items():
        p,asset=build_outdoor(key,spec)
        names=sorted(p.meshes)
        materials=[{'name':n,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.92},'doubleSided':True} for i,n in enumerate(names)]
        asset['model']=write_glb(OUT/'models'/f'{key}.glb',[p.meshes[n] for n in names],materials,[('architecture-'+n,ARCH/'textures'/f'{n}.jpg','image/jpeg') for n in names],[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':i,'sampler':0} for i in range(len(names))],'ITAV Outdoor Village Pack 01',key,ROOT)
        assert asset['model']['triangles']<=1800, key
        assets[key]=asset
        print(key,asset['model']['triangles'],asset['model']['bytes'])
    layout=[*recipe['buildings'],*[{**t,'grounding':False} for t in recipe['placements']]]
    assert len({t['id'] for t in layout})==len(layout)
    assert all(t['asset'] in arch or t['asset'] in assets for t in layout)
    assert set(assets)<=set(t['asset'] for t in layout)
    (OUT/'manifest.json').write_text(json.dumps({'version':1,'unit':'metres','assets':assets,'scene':layout,'grade':recipe['grade'],'landmarks':recipe['landmarks']},indent=2)+'\n')
if __name__=='__main__':main()
