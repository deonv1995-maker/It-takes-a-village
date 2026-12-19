"""Recipe-driven construction art stages; complete variants reference original models."""
import json,math,tempfile
from pathlib import Path
from PIL import Image
from architecture_geometry import Part,MATERIALS,BAY
from build_architecture import building,BUILD_STAGES,OUT as ARCH
from gltf_asset import write_glb

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/construction'
STAGE_LABELS={
 'blueprint':('Marked-out blueprint','Ground-level footprint, bay lines and doorway markers without collision.'),
 'foundation':('Stone foundation and floor','Stone footing, raised plank platform and entrance steps; no wall collision.'),
 'frame':('Structural timber frame','Actual wall posts, cross braces and entrance framing, with no wall infill.'),
 'walls':('Partial wall infill','Alternating installed wall bays share the same posts and doorway positions.'),
 'roof':('Roof framework','Fully infilled walls, exposed original rafters and ridge, with chimney where applicable.'),
 'complete':('Completed structure','The approved original finished building, with roof covering, doors and fitted fixtures.')
}
ORDER=('blueprint',*BUILD_STAGES)

def blueprint(recipe):
    # Original modular footprint, not a second independently authored building.
    w,d=recipe['widthBays']*BAY,recipe['depthBays']*BAY
    p=Part();MATERIALS['plan']=1
    cyan=(.24,.90,.94);muted=(.34,.65,.67)
    def line(x,z,length,along_x=True,tint=cyan,th=.045):
        p.box('plan',(x,.026,z),(length,.018,th) if along_x else (th,.018,length),tint)
    for z in [-d/2,d/2]:line(0,z,w+.05)
    for x in [-w/2,w/2]:line(x,0,d+.05,False)
    for i in range(1,recipe['widthBays']):line(-w/2+i*BAY,0,d,False,muted,.026)
    for i in range(1,recipe['depthBays']):line(0,-d/2+i*BAY,w,True,muted,.026)
    for x in [-w/2,w/2]:
        for z in [-d/2,d/2]:
            p.beam((x,0,z),(x,.34,z),.10,.10,tint=(.91,.84,.66))
            p.box('plan',(x,.33,z),(.115,.05,.115),cyan)
    for side,count,yaw,cx,cz in [('front',recipe['widthBays'],0,0,d/2),('back',recipe['widthBays'],math.pi,0,-d/2),('left',recipe['depthBays'],-math.pi/2,-w/2,0),('right',recipe['depthBays'],math.pi/2,w/2,0)]:
        c,s=math.cos(yaw),math.sin(yaw)
        for j,kind in enumerate(recipe['walls'][side]):
            if kind not in ('doorway','open'):continue
            u=(j-(count-1)/2)*BAY
            mark=Part();half=.53 if kind=='doorway' else .84
            for x in [-half,half]:mark.box('plan',(x,.035,.32),(.05,.028,.64),(.96,.91,.55))
            # A clear path through the opening, not a solid footprint rectangle.
            mark.box('plan',(0,.028,.55),(half*2,.02,.05),(.96,.91,.55))
            p.add(mark,(cx+c*u,0,cz-s*u),yaw)
    return p,{'width':w,'depth':d,'floorHeight':0,'colliders':[],'components':['marked-footprint'],'height':.36}

def export_model(part,key,path,root,full=False):
    names=sorted(part.meshes)
    mats=[{'name':n,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.93},'doubleSided':True} for i,n in enumerate(names)]
    return write_glb(path,[part.meshes[n] for n in names],mats,
        [('construction-plan' if n=='plan' else 'architecture-'+n,(OUT if n=='plan' else ARCH)/'textures'/f'{n}.jpg','image/jpeg') for n in names],
        [{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':i,'sampler':0} for i in range(len(names))],
        'ITAV Architecture Pack 01' if full else 'ITAV Construction Art Pack 01',key,root)

def main():
    for folder in ('models','textures','previews'):(OUT/folder).mkdir(parents=True,exist_ok=True)
    Image.new('RGB',(32,32),(236,236,236)).save(OUT/'textures/plan.jpg',quality=95,subsampling=0)
    rules=json.loads((OUT/'recipes.json').read_text())
    recipes=json.loads((ARCH/'assembly_recipes.json').read_text())
    architecture=json.loads((ARCH/'manifest.json').read_text())['buildings']
    assets={};families={}
    for family in rules['families']:
        r=recipes[family];base=architecture[family];stage_ids=[]
        # Rebuild the full geometry into a temp file and compare against the
        # committed asset. Never rewrite any previously approved model.
        with tempfile.TemporaryDirectory() as td:
            tmp=Path(td);part,meta=building(family,r)
            check=export_model(part,family,tmp/f'{family}.glb',tmp,True)
            assert check['sha256']==base['model']['sha256'],family
            assert all(meta[k]==base[k] for k in meta),family
            print('EXISTING FULL MODEL VERIFIED',family,check['sha256'])
        for index,stage in enumerate(ORDER):
            key=family+'-'+stage;label,desc=STAGE_LABELS[stage]
            if stage=='complete':
                v={**base,'model':dict(base['model'])}
            else:
                part,v=blueprint(r) if stage=='blueprint' else building(family,r,stage)
                v['model']=export_model(part,key,OUT/'models'/f'{key}.glb',ROOT)
                assert v['width']==base['width'] and v['depth']==base['depth']
            v.update(label=label,description=desc,buildingId=family,stageId=stage,stageIndex=index)
            assets[key]=v;stage_ids.append(key)
            print(key,v['model']['triangles'],v['model']['bytes'])
        families[family]={'label':r['label'],'description':r['description'],'stages':stage_ids,
            'entrances':[{'x':(j-(r['widthBays']-1)/2)*BAY,'z':r['depthBays']*BAY/2,'kind':kind} for j,kind in enumerate(r['walls']['front']) if kind in ('doorway','open')]}
    # Scene transforms are common across families. Each benchmark only loads
    # six variants; no 18-model construction load is required.
    yard=rules['yard']
    for family,v in families.items():
        v['layout']=[{'id':stage,'asset':key,'x':plot['x'],'z':plot['z'],'yaw':plot['yaw'],'elevation':yard['grade']['height'],'grounding':False}
            for stage,key,plot in zip(ORDER,v['stages'],yard['plots'])]
        assert len(v['layout'])==len(ORDER)
        v['landmarks']={'lane':yard['entry'],**{s:{'x':plot['reviewX'],'z':plot['z'],'yaw':plot['yaw']+math.pi} for s,plot in zip(ORDER,yard['plots'])}}
    (OUT/'manifest.json').write_text(json.dumps({'version':1,'unit':'metres','stageOrder':list(ORDER),'stageInfo':{k:{'label':v[0],'description':v[1]} for k,v in STAGE_LABELS.items()},'assets':assets,'families':families,'grade':yard['grade']},indent=2)+'\n')

if __name__=='__main__':main()
