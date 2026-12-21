"""Build two deterministic static LOD variants and a semantic wildlife catalogue."""
import json,math
from pathlib import Path
from animal_asset_pipeline import make_fur_texture,build_models
from wildlife_geometry import BUILDERS
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/wildlife'
def main():
    texture=OUT/'textures/fur.jpg'
    make_fur_texture(texture)
    recipes=json.loads((OUT/'recipes.json').read_text())
    assets=build_models(OUT,recipes,{k:(lambda lod,k=k,v=v: BUILDERS[k](lod,surface=v["surfacePass"]) if v.get("surfacePass") else BUILDERS[k](lod)) for k,v in recipes["models"].items()},texture,'wildlife','ITAV Alpha 11F.1 Wildlife Visual','Woodland fur and markings',4400)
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
    manifest={'version':recipes['version'],'unit':'metres','axes':{'up':'+Y','forward':'+Z','ground':'XZ'},'pose':'static-alert','assets':assets,'layout':layout,'landmarks':landmarks,'grade':yard['grade'],'spawnZ':yard['spawnZ'],'lodDistance':yard['lodDistance']}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
