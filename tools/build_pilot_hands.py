"""Build high-detail first-person review assets from the approved pilot source."""
import json
from build_character_pilot import build
from build_animation import ROOT,derive
from gltf_asset import write_glb
from pilot_hand import extract,PilotHandRig,hand_pose
import numpy as np
OUT=ROOT/'art/character-pilot-hands'
def main():
    recipes=json.loads((ROOT/'art/character-pilot/recipes.json').read_text())
    tools=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets']
    for d in ('source-models','models','previews'):(OUT/d).mkdir(parents=True,exist_ok=True)
    cfg={'samplesPerCycle':24,'clips':{'idle':{'seconds':1.6,'loop':True},'grip':{'seconds':1.8,'loop':True},'carry':{'seconds':1.2,'loop':True}}}
    m={'version':'11E.4','fps':24,'previewFrames':12,'unit':'metres','clips':cfg['clips'],'assets':{}}
    for key,recipe in recipes.items():
        pieces,atlas,anchors=build(recipe['gender'],recipe['hair'],recipe['stature'],include_finger_anchors=True)
        for side in ('L','R'):
            human=key+'-'+side.lower();mesh,an=extract(pieces,anchors,side)
            path=OUT/'source-models'/f'{human}-lod0.glb'
            model=write_glb(path,[mesh],[{'name':'Approved pilot atlas','alphaMode':'MASK','alphaCutoff':.5,'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.94}}],[(key+'-atlas',atlas,'image/png')],[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV 11E.4 anatomical arm',human,ROOT)
            p=np.asarray(mesh.p);spec={'anchors':an,'height':float(np.ptp(p[:,1])),'bounds':{'min':p.min(0).tolist(),'max':p.max(0).tolist()},'lods':[model]}
            assert 500<model['triangles']<=5000,model['triangles']
            label=recipe['gender'].title()+' · '+('Left' if side=='L' else 'Right')
            variants=[(human,['idle','grip'],None)]
            # Canonical equipment examples on each hand, with the body's matching sleeve.
            if (key,side)==('pilot-man','R'):variants.append((human+'-axe',['carry'],'stone-axe'))
            if (key,side)==('pilot-woman','L'):variants.append((human+'-torch',['carry'],'unlit-torch'))
            for name,clips,item in variants:
                lod=derive(path,spec,'first-person',clips,cfg,OUT/'models'/f'{name}-lod0.glb',item=tools[item] if item else None,rig_factory=PilotHandRig,pose_fn=hand_pose)
                m['assets'][name]={**spec,'label':label+(' · '+tools[item]['label'] if item else ''),'character':key,'side':side,'pack':'hands','clips':clips,'lods':[lod],'tool':item,'sourceGeometry':model}
                print(name,model['triangles'],lod['jointCount'],flush=True)
    (OUT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
if __name__=='__main__':main()
