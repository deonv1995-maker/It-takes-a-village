"""Generate shared human body/wardrobe presets, independent FP arms, and yard."""
import json,math
from pathlib import Path
from animal_asset_pipeline import build_models
from character_geometry import human, first_person
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/characters'
def main():
    recipe=json.loads((OUT/'recipes.json').read_text());texture=OUT/'textures/cloth-skin.jpg'
    # Resolve named shared body topology budgets once, before export.
    for spec in recipe['models'].values():
        if spec.get('bodyPass'):spec['bodyPass']=recipe['bodyPassProfiles'][spec['bodyPass']]
    y,x=np.mgrid[:128,:128];p=(242+2*np.cos(x*math.tau/8)+2*np.sin(y*math.tau/8)+1.4*np.cos((x+y)*math.tau/16)).astype('uint8')
    Image.fromarray(np.repeat(p[:,:,None],3,axis=2)).save(texture,quality=92,subsampling=0)
    def build(group,fn,kind,grounded,budget):
        return build_models(OUT,{'models':recipe[group]},{k:lambda lod,v=v:fn(lod,v) for k,v in recipe[group].items()},texture,kind,'ITAV Character Pack 01','Character cloth and skin',budget,grounded=grounded,texture_name='character-cloth-skin-v1',min_height=.05 if not grounded else .25)
    assets=build('models',human,'character',True,13000)
    hands=build('hands',first_person,'first-person-arm',False,5000)
    for v in hands.values():v['gripFrame']={'origin':[0,0,0],'handleAxis':[1,0,0],'palmNormal':[0,1,0]}
    layout=[];landmarks={'lane':{'label':'Character yard entrance','x':0,'z':recipe['yard']['spawnZ'],'yaw':0}}
    for i,(k,v) in enumerate(assets.items()):
        side=-1 if i%2==0 else 1;z=18-(i//2)*8;x=side*5
        layout.append({'id':k,'asset':k,'x':x,'z':z,'yaw':-side*math.pi/2,'grounding':False})
        landmarks[k]={'label':v['label']+' — '+k.replace('-',' '),'x':side*2.6,'z':z,'yaw':side*math.pi/2,'pitch':round(math.atan2(v['height']*.55-1.7,2.4),5)}
        # Camera yaw points toward the exhibit, opposite the character's facing.
    manifest={'version':1,'unit':'metres','axes':{'up':'+Y','forward':'+Z','ground':'XZ'},'pose':'static-relaxed','assets':assets,'hands':hands,'layout':layout,'landmarks':landmarks,**recipe['yard'],'sharedTexture':'art/characters/textures/cloth-skin.jpg'}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
