"""Build domestic animal catalogue and the farm observation yard."""
import math,json
from pathlib import Path
from animal_asset_pipeline import build_models,make_fur_texture
from livestock_geometry import BUILDERS
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/livestock'
def main():
    recipes=json.loads((OUT/'recipes.json').read_text())
    shared=ROOT/'art/wildlife/textures/fur.jpg'
    if not shared.exists():make_fur_texture(shared)
    assets=build_models(OUT,recipes,{k:(lambda lod,k=k,v=v: BUILDERS[k](lod,surface=v["surfacePass"]) if v.get("surfacePass") else BUILDERS[k](lod)) for k,v in recipes["models"].items()},shared,'livestock','ITAV Livestock Pack 01','Farm animal coat and markings',5000)
    yard=recipes['yard'];architecture=json.loads((ROOT/'art/architecture/manifest.json').read_text())['buildings']
    layout=[];landmarks={'lane':{'label':'Farm approach','x':0,'z':yard['spawnZ'],'yaw':0}}
    for p in yard['plots']:
        x,z=p['x'],p['z'];side=1 if x<0 else -1
        assert p['building'] in architecture
        layout.append({'id':p['id']+'-shelter','asset':p['building'],'x':p['buildingX'],'z':z,'yaw':side*math.pi/2})
        for i,(key,dx,dz,yaw) in enumerate(p['animals']):
            assert assets[key]['housing']==p['building'],(key,p['building'])
            layout.append({'id':p['id']+'-'+str(i+1),'asset':key,'x':round(x+dx,3),'z':round(z+dz,3),'yaw':yaw,'grounding':False})
        d=p['distance'];h=assets[p['animals'][0][0]]['height']
        landmarks[p['id']]={'label':p['label'],'x':round(x+side*d,3),'z':z,'yaw':-side*math.pi/2,'pitch':round(math.atan2(h*.52-1.7,d),5)}
    assert set(assets)=={t['asset'] for t in layout if t['asset'] in assets}
    manifest={'version':1,'unit':'metres','axes':{'up':'+Y','forward':'+Z','ground':'XZ'},'pose':'static-alert','assets':assets,'layout':layout,'landmarks':landmarks,'grade':yard['grade'],'spawnZ':yard['spawnZ'],'lodDistance':yard['lodDistance'],'sharedTexture':'art/wildlife/textures/fur.jpg'}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
