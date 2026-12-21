"""Publish a side-by-side visual study without changing the NPC or livestock routes."""
import argparse,copy,html,json,math,re,shutil,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PILOT=ROOT/'art/equine-master'
def scene_of(path):
    return json.loads(re.search(r'<script id="scene-data" type="application/json">(.*?)</script>',path.read_text(),re.S)[1])
def bounds_of(path):
    b=path.read_bytes();d=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
    a=d['accessors'][d['meshes'][0]['primitives'][0]['attributes']['POSITION']]
    return {'min':a['min'],'max':a['max']}
def build(dist):
    dist=Path(dist)
    source=(dist/'equine-anatomy/index.html').read_text()
    base=scene_of(dist/'equine-anatomy/index.html')
    old=copy.deepcopy(base['assets']['refined-horse']);old['label']='11F.4 anatomy rebuild'
    new=copy.deepcopy(json.loads((PILOT/'manifest.json').read_text())['assets']['master-horse'])
    for lod in new['lods']:lod['url']='../equine-master-models/'+Path(lod['path']).name
    new['model']=new['lods'][0]
    npc=copy.deepcopy(scene_of(dist/'npc-motion/index.html')['npc']['woodcutter'])
    npc['label']='Current NPC · Woodcutter';npc['kind']='character';npc['model']=npc['lods'][0]
    b=npc['bounds']=bounds_of(dist/'npc-motion'/npc['model']['url'])
    npc.update(width=b['max'][0]-b['min'][0],depth=b['max'][2]-b['min'][2],colliders=[],floorHeight=0)
    scene={'assets':{'old-horse':old,'refined-horse':new,'woodcutter':npc},'gallery':'../equine-master-gallery/',
           'layout':[{'id':'old','asset':'old-horse','x':-3.1,'z':1,'yaw':math.pi/2,'grounding':False},
                     {'id':'refined','asset':'refined-horse','x':.6,'z':1,'yaw':math.pi/2,'grounding':False},
                     {'id':'npc','asset':'woodcutter','x':2.45,'z':1,'yaw':0,'grounding':False}],
           'grade':{'x':0,'z':3,'width':26,'depth':22,'height':0,'blend':6},
           'landmarks':{'lane':{'label':'All three models','x':0,'z':9,'yaw':0},
                        'original':{'label':'Previous horse','x':-3.1,'z':4.5,'yaw':0,'pitch':-.13},
                        'pilot':{'label':'Candidate horse & NPC','x':1.35,'z':5.3,'yaw':0,'pitch':-.12},
                        'face':{'label':'Horse facial detail','x':2.6,'z':3.3,'yaw':-.35,'pitch':0}},
           'spawnZ':9,'lodDistance':12}
    pattern=r'(<script id="scene-data" type="application/json">)(.*?)(</script>)'
    yard=re.sub(pattern,lambda m:m[1]+json.dumps(scene,separators=(',',':'))+m[3],source,flags=re.S)
    labels=''.join(f'<option value="{key}">{html.escape(v["label"])}</option>' for key,v in scene['landmarks'].items())
    yard=re.sub(r'(<select id="landmark">).*?(</select>)',lambda m:m[1]+labels+m[2],yard,flags=re.S)
    for a,b in [('Alpha 11F.4','Alpha 11F.5'),('Horse Anatomy Yard','Horse Quality Yard'),('Preparing the anatomy comparison','Preparing the candidate comparison'),('../equine-anatomy-previews/anatomical-horse.jpg','../equine-master-previews/master-horse.jpg'),('Anatomical bay horse','Bay horse candidate'),('../equine-anatomy-gallery/','../equine-master-gallery/')]:yard=yard.replace(a,b)
    # Preserve scene URLs from the current NPC release rather than duplicate the character.
    for folder,content in [('equine-master',yard),('equine-master-gallery',gallery(old,new,npc))]:
        d=dist/folder;d.mkdir(exist_ok=True);(d/'index.html').write_text(content)
    for kind in ('models','previews'):
        d=dist/('equine-master-'+kind);d.mkdir(exist_ok=True)
        for file in (PILOT/kind).iterdir():shutil.copy2(file,d/file.name)
    root=dist/'index.html';page=root.read_text();link='<a href="equine-master-gallery/">Horse Quality 11F.5</a>'
    if link not in page:page=page.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios">'+link,1)
    root.write_text(page)
def gallery(old,new,npc):
    cards=[]
    for view,title in [('', 'Three-quarter view'),('-profile','Side profile')]:
        cards.append(f'<section><h2>{title}</h2><div class="compare"><figure><img src="../equine-anatomy-previews/anatomical-horse{view}.jpg" alt="11F.4 horse"><figcaption>11F.4 anatomy rebuild</figcaption></figure><figure><img src="../equine-master-previews/master-horse{view}.jpg" alt="11F.5 horse"><figcaption>11F.5 candidate</figcaption></figure></div></section>')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Horse and NPC Quality · Alpha 11F.5</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#17261e;color:#e9eddf;font:16px system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:22px}}h1,h2{{font-family:Georgia,serif;font-weight:400}}h1{{font-size:clamp(28px,5vw,46px);margin:16px 0 8px}}h2{{font-size:24px;margin-bottom:12px}}p{{color:#c6d0bf;line-height:1.5}}nav{{display:flex;gap:10px;flex-wrap:wrap}}a{{display:inline-block;color:#eaf0e2;background:#304638;border:1px solid #788d76;padding:10px 15px;border-radius:8px;text-decoration:none}}.primary{{background:#d0ddac;color:#213322}}.compare{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}figure{{margin:0;background:#24372a;border-radius:10px;overflow:hidden}}img{{display:block;width:100%;height:auto}}figcaption{{padding:10px;font-size:14px}}section{{margin:26px 0}}.note{{border-top:1px solid #526354;padding-top:16px}}@media(max-width:500px){{main{{padding:12px}}.compare{{gap:6px}}figcaption{{padding:8px;font-size:12px}}}}
</style></head><body><main><nav><a href="../">Asset Studio</a><a class="primary" href="../equine-master/">Compare in 3D</a></nav><h1>Horse quality · Alpha 11F.5</h1><p>A separate CC0 horse candidate from Mint, reduced for mobile and scaled to 2.08 m overall height. Judge the shape, coat and proportions against the current villager. The previous horse remains available.</p><figure><img src="../equine-master-previews/npc-comparison.jpg" alt="Candidate horse and current woodcutter at scale"><figcaption>Current woodcutter and candidate bay horse · static review</figcaption></figure><section><h2>Untextured silhouette</h2><figure><img src="../equine-master-previews/clay-profile.jpg" alt="Clay silhouette"><figcaption>Geometry-only review</figcaption></figure></section>{''.join(cards)}<p class="note">Near detail: {new['lods'][0]['triangles']:,} horse triangles, {npc['lods'][0]['triangles']:,} woodcutter triangles. Far horse: {new['lods'][1]['triangles']:,}. Static models, not animation approval. Source: <a href="https://mint.gg/free-3d-models/bay-horse">Mint Bay Horse (CC0)</a>. No rig or animation has been imported.</p></main></body></html>'''
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('dist');build(p.parse_args().dist)
