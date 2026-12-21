"""Add an isolated before/after review to the existing Asset Studio distribution."""
import argparse,copy,html,json,math,re,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PILOT=ROOT/'art/animal-pilot'
def build(dist):
    dist=Path(dist); old=(dist/'livestock/index.html').read_text()
    pattern=r'(<script id="scene-data" type="application/json">)(.*?)(</script>)'
    base=json.loads(re.search(pattern,old,re.S)[2])
    new=copy.deepcopy(json.loads((PILOT/'manifest.json').read_text())['assets']['chestnut-horse'])
    horse=copy.deepcopy(base['assets']['horse']);horse['label']='Existing bay horse'
    for lod in new['lods']:
        lod['url']='../animal-quality-models/'+Path(lod['path']).name
    new['model']=new['lods'][0]
    scene={'assets':{'horse':horse,'chestnut-horse':new},'gallery':'../animal-quality-gallery/',
           'layout':[{'id':'existing','asset':'horse','x':-2.3,'z':1,'yaw':math.pi/2,'grounding':False},
                     {'id':'pilot','asset':'chestnut-horse','x':2.3,'z':1,'yaw':math.pi/2,'grounding':False}],
           'grade':{'x':0,'z':3,'width':24,'depth':22,'height':0,'blend':6},
           'landmarks':{'lane':{'label':'Both horses · comparison','x':0,'z':8,'yaw':0},
                        'original':{'label':'Original horse · left','x':-2.3,'z':4.5,'yaw':0,'pitch':-.13},
                        'pilot':{'label':'New horse · right','x':2.3,'z':4.5,'yaw':0,'pitch':-.13}},
           'spawnZ':8,'lodDistance':12}
    yard=re.sub(pattern,lambda m:m[1]+json.dumps(scene,separators=(',',':'))+m[3],old,flags=re.S)
    labels=''.join(f'<option value="{key}">{html.escape(v["label"])}</option>' for key,v in scene['landmarks'].items())
    yard=re.sub(r'(<select id="landmark">).*?(</select>)',lambda m:m[1]+labels+m[2],yard,flags=re.S)
    for a,b in [('It Takes a Village — Livestock','It Takes a Village — Animal Quality'),('Livestock Observation Farm','Animal Quality Yard'),('Livestock benchmark · Alpha 11D.4b','Static comparison · Alpha 11F.2'),('Observe animals','Inspect horse'),('Preparing the farm','Preparing the comparison'),('../livestock-previews/lineup.jpg','../animal-quality-previews/chestnut-horse.jpg'),('Actual livestock model lineup','New chestnut horse'),('<a href="../">Asset Studio</a>','<a href="../animal-quality-gallery/">Comparison gallery</a>')]:
        yard=yard.replace(a,b)
    for folder,content in [('animal-quality',yard),('animal-quality-gallery',gallery(horse,new))]:
        d=dist/folder;d.mkdir(exist_ok=True);(d/'index.html').write_text(content)
    for kind in ('models','previews'):
        d=dist/('animal-quality-'+kind);d.mkdir(exist_ok=True)
        for file in (PILOT/kind).iterdir():shutil.copy2(file,d/file.name)
    root=dist/'index.html';page=root.read_text();link='<a href="animal-quality-gallery/">Animal Quality 11F.2</a>'
    if link not in page:page=page.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios">'+link,1)
    root.write_text(page)
def gallery(old,new):
    cards=[]
    for view,title in [('', 'Three-quarter view'),('-profile','Side profile')]:
        cards.append(f'''<section><h2>{title}</h2><div class="compare"><figure><img src="../livestock-previews/horse{view}.jpg" alt="Original horse {title}"><figcaption>Previous bay horse</figcaption></figure><figure><img src="../animal-quality-previews/chestnut-horse{view}.jpg" alt="New chestnut horse {title}"><figcaption>11F.2 chestnut anatomy pilot</figcaption></figure></div></section>''')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Animal Quality · Alpha 11F.2</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#17261e;color:#e9eddf;font:16px system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:22px}}h1,h2{{font-family:Georgia,serif;font-weight:400}}h1{{font-size:clamp(28px,5vw,46px);margin:16px 0 8px}}h2{{font-size:24px;margin-bottom:12px}}p{{color:#c6d0bf;line-height:1.5}}nav{{display:flex;gap:10px;flex-wrap:wrap}}a{{display:inline-block;color:#eaf0e2;background:#304638;border:1px solid #788d76;padding:10px 15px;border-radius:8px;text-decoration:none}}.primary{{background:#d0ddac;color:#213322}}.compare{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}figure{{margin:0;background:#24372a;border-radius:10px;overflow:hidden}}img{{display:block;width:100%;height:auto}}figcaption{{padding:10px;font-size:14px}}section{{margin:26px 0}}.note{{border-top:1px solid #526354;padding-top:16px}}@media(max-width:500px){{main{{padding:12px}}.compare{{gap:6px}}figcaption{{padding:8px;font-size:12px}}}}
</style></head><body><main><nav><a href="../">Asset Studio</a><a class="primary" href="../animal-quality/">Walkable 3D comparison</a></nav><h1>Animal quality · Alpha 11F.2</h1><p>Compare the previous horse with the original chestnut anatomy pilot. Matched camera views use the actual game meshes. Evaluate the face, shoulders, hindquarters, legs, hoof shapes and coat.</p>{''.join(cards)}<p class="note">Static review only. Previous: {old['lods'][0]['triangles']:,} near triangles. Pilot: {new['lods'][0]['triangles']:,} near / {new['lods'][1]['triangles']:,} far triangles. Animation and wider herd variants are not part of this pass.</p><nav><a href="../animal-quality-models/chestnut-horse-lod0.glb">Inspect near GLB</a><a href="../animal-quality-models/chestnut-horse-lod1.glb">Inspect far GLB</a></nav></main></body></html>'''
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('dist');build(parser.parse_args().dist)
