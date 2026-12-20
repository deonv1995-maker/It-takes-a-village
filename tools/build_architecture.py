"""Build modular village assets and recipe-assembled GLBs from the original material art."""
from pathlib import Path
import json,math,random
from PIL import Image
import numpy as np
from architecture_geometry import *
from gltf_asset import write_glb

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/architecture'
for d in ('models','textures','previews'): (OUT/d).mkdir(parents=True,exist_ok=True)
LAYERS=list(MATERIALS)
def make_textures():
 atlas=Image.open(OUT/'source/village-material-sheet.png').convert('RGB');w,h=atlas.size
 # The roof/board courses need their direction preserved. Overlapping source pixels
 # softly periodize the sample; don't smear a single edge into a band.
 for i,name in enumerate(LAYERS):
  col,row=i%3,i//3;tile=atlas.crop((round(w*col/3)+5,round(h*row/2)+5,round(w*(col+1)/3)-5,round(h*(row+1)/2)-5))
  n=384;k=16;a=np.asarray(tile.resize((n+2*k,n+2*k),Image.Resampling.LANCZOS),dtype=np.float32)
  for axis in (0,1):
   b=np.swapaxes(a,0,axis);out=b[k:k+n].copy();f=(.25+.25*np.cos(np.linspace(0,math.pi,k)))[:,None,None]
   out[:k]=out[:k]*(1-f)+b[k+n:k+n+k]*f;out[-k:]=out[-k:]*(1-f[::-1])+b[:k]*f[::-1];a=np.swapaxes(out,0,axis)
  Image.fromarray(np.clip(a,0,255).astype('uint8')).save(OUT/'textures'/f'{name}.jpg',quality=91,optimize=True,subsampling=0)

def well_water_texture():
 n=256;y,x=np.mgrid[0:n,0:n];x=x/n*math.tau;y=y/n*math.tau
 v=(np.sin(5*y+1.4*np.sin(2*x))+np.sin(4*x-7*y)*.38)
 glint=np.maximum(v-.75,0)*17
 rgb=np.stack([34+3*v+glint,67+5*v+glint,64+4*v+glint],axis=-1)
 Image.fromarray(rgb.clip(0,255).astype('uint8')).save(OUT/'textures/well-water.jpg',quality=92,subsampling=0)
def export(p,key):
 if 'well-water' in p.meshes:well_water_texture()

 names=sorted(p.meshes);materials=[{'name':n,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.34 if n=='well-water' else .93},'doubleSided':True} for i,n in enumerate(names)]
 return write_glb(OUT/'models'/f'{key}.glb',[p.meshes[n] for n in names],materials,[('architecture-'+n,OUT/'textures'/f'{n}.jpg','image/jpeg') for n in names],[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':i,'sampler':0} for i in range(len(names))],'ITAV Architecture Pack 01',key,ROOT)
def step(p,x,z,wide=1.35):
 p.box('masonry',(x,.065,z+.23),(wide,.13,.48))
 p.box('masonry',(x,.147,z+.04),(wide,.14,.43))

# Construction stage identifiers are stable art metadata, not gameplay rules.
# The default full build follows the original operations in their original order.
BUILD_STAGES=('foundation','frame','walls','roof','complete')
def timber_only(part):
 result=Part()
 if 'timber' in part.meshes:result.meshes['timber']=part.meshes['timber']
 return result

def building(key,r,stage='complete'):
 level=BUILD_STAGES.index(stage)
 framed=level>=1;walls=level>=2;roof=level>=3;complete=level==4
 p=Part();w=r['widthBays']*BAY;d=r['depthBays']*BAY;fy=.20;ey=fy+WALL_H;rise=r['rise'];fill=r['fill'];coll=[];parts=[]
 # The continuous floor/foundation is lower than the doorway threshold; ground layout levels
 # the footprint at the benchmark. Foundation walls extend below grade.
 p.add(floor(w,d),(0,fy,0));parts.append('floor')
 for side,count,yaw,cx,cz in [('front',r['widthBays'],0,0,d/2),('back',r['widthBays'],math.pi,0,-d/2),('left',r['depthBays'],-math.pi/2,-w/2,0),('right',r['depthBays'],math.pi/2,w/2,0)]:
  assert len(r['walls'][side])==count
  c,s=math.cos(yaw),math.sin(yaw)
  for j,kind in enumerate(r['walls'][side]):
   u=(j-(count-1)/2)*BAY;x=cx+c*u;z=cz-s*u
   if framed:
    # Partial walls alternate infilled bays, leaving recognizable exposed frames.
    installed=roof or (walls and (j+(side in ('back','right')))%2==0)
    p.add(wall(kind,fill,frame_only=not installed),(x,fy,z),yaw)
    parts.append(('wall-' if installed else 'frame-')+kind)
   p.add(foundation(BAY,.36,.49),(x,fy,z),yaw)
   # Collider intervals around the actual voids, local building frame.
   intervals=[(-1,1)] if kind not in ('doorway','open') else ([(-1,-.53),(.53,1)] if kind=='doorway' else [(-1,-.84),(.84,1)])
   for l,h in intervals if framed else []:
    u0=(l+h)/2;coll.append({'x':round(x+c*u0,5),'z':round(z-s*u0,5),'halfX':round((h-l)/2,5),'halfZ':.13,'yaw':yaw})
   if side=='front' and kind=='doorway':
    if r['door'] and complete:
     # Door leaf hinged inward at left hand jamb; aperture remains navigable.
     angle=math.pi*.48;p.add(door(),(x-.53+math.cos(angle)*.515,fy,z-math.sin(angle)*.515),angle)
     # Rotate leaf inward (-Z) instead of an exterior barrier.
    step(p,x,d/2);parts.append('door' if complete else 'entry-step')
   if side=='front' and kind=='open':step(p,x,d/2,1.75)
 # Roof assembly and the skeleton share the same roof parts and transforms.
 if roof:
  # Roof split into standard two metre bays; same authoring function as roof modules.
  for side in [-1,1]:
   run=w/2+.43
   for j in range(r['depthBays']):
    length=2.0+(.36 if j in (0,r['depthBays']-1) else 0)
    z=(j-(r['depthBays']-1)/2)*2 + (-.18 if j==0 else .18 if j==r['depthBays']-1 else 0)
    part=roof_half(r['roof'],run,rise,length,-side)
    p.add(part if complete else timber_only(part),(side*run,ey,z))
    parts.append('roof-'+r['roof'] if complete else 'roof-frame')
  for z,yaw in [(d/2,0),(-d/2,math.pi)]:
   part=gable(w,rise-.05,fill,max(.05,rise*.43/(w/2+.43)-.05))
   p.add(part if complete else timber_only(part),(0,ey-.015,z),yaw)
  p.beam((0,ey+rise+.025,-d/2-.48),(0,ey+rise+.025,d/2+.48),.18 if r['roof']=='thatch' else .14,.18)
  for z in [-d/2-.37,d/2+.37]:
   for s in [-1,1]:p.beam((s*.46,ey+rise-.27,z),(-s*.10,ey+rise+.15,z),.12,.12)
 if r['hearth'] and roof:
  hx=-w*.28;hz=-d/2+.46;p.add(fireplace(),(hx,fy,hz));parts.append('fireplace')
  p.add(chimney(ey+rise+.65-(fy+1.86)),(hx,fy+1.86,hz-.11));parts.append('chimney')
  coll.append({'x':hx,'z':hz,'halfX':.83,'halfZ':.48,'yaw':0})
 if r['porch'] and framed:
  # Lean-to porch roof built from the same generic roof strip (rotated to run along depth).
  for x in [-.94,.94]:p.beam((x,0,d/2+1.03),(x,2.18,d/2+1.03),.15,.15)
  p.beam((-1.13,2.19,d/2+1.03),(1.13,2.19,d/2+1.03),.15,.17)
  if roof:
   part=roof_half('thatch',1.40,.51,2.46,1)
   p.add(part if complete else timber_only(part),(0,2.24,d/2+1.24),math.pi/2)
  for x in [-.94,.94]:
   p.beam((x,1.65,d/2+1.03),(x,2.18,d/2+.54),.10,.10)
   coll.append({'x':x,'z':d/2+1.03,'halfX':.085,'halfZ':.085,'yaw':0})
 if r['bench'] and complete:
  p.add(bench(),(-w*.25,fy,-d/2+.70));p.add(bench(),(w*.27,fy,-d/2+.70));parts.append('workbench')
  for x in (-w*.25,w*.27):coll.append({'x':x,'z':-d/2+.70,'halfX':.94,'halfZ':.34,'yaw':0})
 height=(ey+rise+.65 if r['hearth'] else ey+rise+.20) if complete else max(v[1] for m in p.meshes.values() for v in m.p)
 return p,{'width':w,'depth':d,'floorHeight':fy,'colliders':coll,'components':parts,'height':height}

def main():
 make_textures()
 post=Part();post.beam((0,0,0),(0,2.62,0),.18,.18)
 modules={
  'wall-solid':('Timber frame and lime plaster wall',wall('solid')),
  'wall-window':('Framed window and wooden shutters',wall('window')),
  'wall-doorway':('Open framed doorway',wall('doorway')),
  'wall-open':('Open workshop wall bay',wall('open')),
  'foundation':('Stone foundation span',foundation()),
  'floor':('Plank floor section',floor()),
  'post':('Bevel-cut timber post',post),
  'roof-thatch':('Thatch roof half bay',roof_half('thatch')),
  'roof-shingle':('Split timber shingle roof half bay',roof_half('shingle')),
  'gable':('Timber frame gable',gable()),
  'door':('Braced plank door',door()),
  'fireplace':('Open stone hearth',fireplace()),
  'chimney':('Hollow stone chimney',chimney()),
  'fence':('Timber fence span',fence()),
  'gate':('Braced wooden gate',fence(True)),
  'workbench':('Carpenter’s workbench',bench()),
  'well':('Roofed village well',well()),
 }
 manifest={'version':1,'unit':'metres','bayWidth':BAY,'wallHeight':WALL_H,'materials':list(LAYERS),'modules':{},'buildings':{}}
 for key,(label,part) in modules.items():
  manifest['modules'][key]={'label':label,'model':export(part,key)}
 for key,r in json.loads((OUT/'assembly_recipes.json').read_text()).items():
  part,m=building(key,r);manifest['buildings'][key]={'label':r['label'],'description':r['description'],**m,'model':export(part,key)}
 from residential_geometry import build_residence
 residential=json.loads((OUT/'residential_recipes.json').read_text())
 for key,r in residential['buildings'].items():
  part,m=build_residence(key,r);manifest['buildings'][key]={'label':r['label'],'description':r['description'],**m,'model':export(part,key)}
 for key in residential['existing']:manifest['buildings'][key]['residential']=True;manifest['buildings'][key]['stories']=1
 manifest['residential']=[*residential['existing'],*residential['buildings']]
 from agriculture_geometry import build_farm
 farms=json.loads((OUT/'agriculture_recipes.json').read_text())
 for key,r in farms['buildings'].items():
  part,m=build_farm(key,r);manifest['buildings'][key]={'label':r['label'],'description':r['description'],**m,'model':export(part,key)}
 manifest['agriculture']=list(farms['buildings']);manifest['farmScene']=farms['scene']
 from production_geometry import build_production, make_prop_textures, EXTRA
 production=json.loads((OUT/'production_recipes.json').read_text())
 make_prop_textures(OUT/'textures')
 for key,r in production['buildings'].items():
  part,m=build_production(key,r);manifest['buildings'][key]={'label':r['label'],'description':r['description'],**m,'model':export(part,key)}
 manifest['production']=list(production['buildings']);manifest['productionScene']=production['scene'];manifest['productionWater']=production['water'];manifest['materials'].extend(EXTRA);manifest['materials'].append('well-water')
 from civic_geometry import build_civic
 civic=json.loads((OUT/'civic_recipes.json').read_text())
 for key,r in civic['buildings'].items():
  part,m=build_civic(key,r);manifest['buildings'][key]={'label':r['label'],'description':r['description'],**m,'model':export(part,key)}
 manifest['civic']=list(civic['buildings']);manifest['civicScene']=civic['scene'];manifest['civicGrade']=civic['grade']
 from infrastructure_geometry import build_infrastructure
 infra=json.loads((OUT/'infrastructure_recipes.json').read_text())
 for key,r in infra['buildings'].items():
  part,m=build_infrastructure(key,r);manifest['buildings'][key]={'label':r['label'],'description':r['description'],**m,'model':export(part,key)}
 manifest['infrastructure']=list(infra['buildings']);manifest['infrastructureScene']=infra['scene'];manifest['infrastructureGrade']=infra['grade'];manifest['infrastructureWater']=infra['water'];manifest['infrastructureLandmarks']=infra['landmarks']
 # All positions in metres, local +Z faces the village lane.
 manifest['scene']=[
  {'id':'cottage-west','asset':'cottage','x':-6.8,'z':18,'yaw':1.37},
  {'id':'workshop-east','asset':'workshop','x':9.3,'z':11.2,'yaw':-1.48},
  {'id':'storehouse-north','asset':'storehouse','x':-7.6,'z':-.3,'yaw':1.15},
  {'id':'well','asset':'well','x':8.2,'z':25.9,'yaw':.12,'width':2.25,'depth':2.1,'radius':1.0},
  {'id':'fence-west-1','asset':'fence','x':-5.8,'z':25.3,'yaw':.08,'width':2.05,'depth':.25},
  {'id':'gate-west','asset':'gate','x':-3.8,'z':25.13,'yaw':.08,'width':2.05,'depth':.25},
  {'id':'fence-west-2','asset':'fence','x':-7.79,'z':25.48,'yaw':.08,'width':2.05,'depth':.25}
 ]
 manifest['scene'].extend(residential['scene'])
 (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for group in ['modules','buildings']:
  for key,s in manifest[group].items():print(key,s['model']['triangles'],s['model']['bytes'])
if __name__=='__main__':main()
