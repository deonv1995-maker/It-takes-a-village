"""Generate equipment GLBs and deterministic non-overlapping bench exhibits."""
import json,math
import numpy as np
from PIL import Image
from pathlib import Path
from equipment_geometry import build_equipment
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/equipment';ARCH=ROOT/'art/architecture'
def pack(items,assets,workbench):
    # The usable top is derived from geometry bounds; margins exclude bench vice.
    # Place in rows, sorted by depth, so large scythe/net receive a full row.
    xmin,xmax,zmin,zmax=workbench['displaySurface']['bounds']
    gap=.045
    rows=[];current=[];width=depth=0;result=[]
    for k in sorted(items,key=lambda k:-(assets[k]['bounds']['max'][2]-assets[k]['bounds']['min'][2])):
        b=assets[k]['bounds'];w=b['max'][0]-b['min'][0];d=b['max'][2]-b['min'][2]
        if current and width+gap+w>xmax-xmin+1e-6:
            rows.append((current,width,depth));current=[];width=depth=0
        width+=w+(gap if current else 0);depth=max(depth,d);current.append((k,w,d))
    if current:rows.append((current,width,depth))
    total=sum(row[2] for row in rows)+gap*(len(rows)-1)
    assert total<=zmax-zmin+1e-6,(items,total,zmax-zmin)
    rowz=(zmin+zmax-total)/2
    for entries,width,depth in rows:
        rowx=(xmin+xmax-width)/2
        for k,w,d in entries:
            b=assets[k]['bounds'];result.append((k,round(rowx-b['min'][0],6),round(rowz+(depth-d)/2-b['min'][2],6)))
            rowx+=w+gap
        rowz+=depth+gap
    return result
def main():
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    (OUT/'textures').mkdir(exist_ok=True)
    # Seamless neutral low-contrast organic mottle; vertex colours provide hue.
    n=256;y,x=np.mgrid[0:n,0:n];x=x/n*math.tau;y=y/n*math.tau
    v=218+5*np.sin(4*x+2*y)+3*np.cos(7*x-3*y)+4*np.cos(2*x+5*y)+2*np.sin(18*x+11*y)
    rgb=np.stack([v,v,v],axis=-1).clip(0,255).astype('uint8')
    Image.fromarray(rgb).save(OUT/'textures/organic.jpg',quality=91,subsampling=0)

    r=json.loads((OUT/'recipes.json').read_text());arch=json.loads((ARCH/'manifest.json').read_text())['buildings'];assets={}
    for k,spec in r['assets'].items():
        p,v=build_equipment(k,spec);names=sorted(p.meshes)
        materials=[{'name':n,'pbrMetallicRoughness':{'baseColorTexture':{'index':i},'metallicFactor':0,'roughnessFactor':.92},'doubleSided':True} for i,n in enumerate(names)]
        v['model']=write_glb(OUT/'models'/f'{k}.glb',[p.meshes[n] for n in names],materials,[('architecture-'+n,(OUT if n=='organic' else ARCH)/'textures'/f'{n}.jpg','image/jpeg') for n in names],[{'wrapS':10497,'wrapT':10497,'minFilter':9987,'magFilter':9729}],[{'source':i,'sampler':0} for i in range(len(names))],'ITAV Equipment and Resource Pack 01',k,ROOT)
        assert v['model']['triangles']<=2500,k
        assets[k]=v;print(k,v['model']['triangles'],v['model']['bytes'])
    wb=assets['workbench']
    # Named station surface and safe usable bounds originate in the geometry.
    layout=[*r['buildings'],*[{**t,'grounding':False,'elevation':0} for t in r['stations']]]
    for t in r['displays']:
        layout.append({k:v for k,v in t.items() if k not in ['items','label']}|{'grounding':False,'elevation':0})
        q=t['yaw'];c,s=math.cos(q),math.sin(q)
        for k,x,z in pack(t['items'],assets,wb):
            layout.append({'id':t['id']+'-'+k,'asset':k,'parent':t['id'],'surface':'top','localX':x,'localZ':z,'x':round(t['x']+c*x+s*z,6),'z':round(t['z']-s*x+c*z,6),'yaw':q,'elevation':wb['surfaces']['top'],'grounding':False})
    assert len({t['id'] for t in layout})==len(layout)
    assert all(t['asset'] in arch or t['asset'] in assets for t in layout)
    assert set(assets)<=set(t['asset'] for t in layout)
    (OUT/'manifest.json').write_text(json.dumps({'version':1,'unit':'metres','axes':{'up':'+Y','handheldLongAxis':'+X','restingPlane':'XZ'},'assets':assets,'scene':layout,'grade':r['grade'],'landmarks':r['landmarks'],'displays':r['displays']},indent=2)+'\n')
if __name__=='__main__':main()
