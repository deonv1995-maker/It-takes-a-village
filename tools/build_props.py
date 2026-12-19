"""Build independent reusable interior models, using existing architecture textures."""
import math,json
from pathlib import Path
from prop_geometry import build_prop
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/props';ARCH=ROOT/'art/architecture'
def main():
 (OUT/'models').mkdir(parents=True,exist_ok=True)
 r=json.loads((OUT/'interior_recipes.json').read_text());a=json.loads((ARCH/'manifest.json').read_text());assets={}
 for key,spec in r['assets'].items():
  p,m=build_prop(key,spec);names=sorted(p.meshes)
  materials=[{'name':n,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.92},'doubleSided':True} for i,n in enumerate(names)]
  m['model']=write_glb(OUT/'models'/f'{key}.glb',[p.meshes[n] for n in names],materials,[('architecture-'+n,ARCH/'textures'/f'{n}.jpg','image/jpeg') for n in names],[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':i,'sampler':0} for i in range(len(names))],'ITAV Standalone Interior Pack 01',key,ROOT)
  assets[key]=m;print(key,m['model']['triangles'],m['model']['bytes'])
 # Resolve authored hierarchical placement to flat renderer transforms. Parent
 # floor/surface anchors are a single source of height, not duplicated constants.
 items=[{**t,'elevation':0} for t in r['houses']];lookup={t['id']:t for t in items}
 for t in r['placements']:
  x,z,yaw=t['x'],t['z'],t['yaw'];parent=t.get('parent');elevation=t.get('elevation',0)
  if parent:
   b=lookup[parent];s=(assets.get(b['asset']) or a['buildings'][b['asset']]);q=b['yaw'];c,ss=math.cos(q),math.sin(q)
   x,z=b['x']+c*x+ss*z,b['z']-ss*x+c*z;yaw+=q
   elevation=b['elevation']+(s['surfaces'][t['surface']] if 'surface' in t else s['floorHeight'])
  item={**t,'x':round(x,6),'z':round(z,6),'yaw':yaw,'elevation':round(elevation,6),'grounding':False}
  lookup[item['id']]=item;items.append(item)
 assert len(lookup)==len(items)
 (OUT/'manifest.json').write_text(json.dumps({'version':1,'unit':'metres','assets':assets,'scene':items,'grade':r['grade'],'landmarks':r['landmarks']},indent=2)+'\n')
if __name__=='__main__':main()
