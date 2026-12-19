"""Construction-stage art comparison and three lightweight walkable yards."""
import json,shutil
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
def build_construction_benchmark(dist,template):
    m=json.loads((ROOT/'art/construction/manifest.json').read_text())
    for d in ('construction-gallery','construction-models','construction-previews'):(dist/d).mkdir(exist_ok=True)
    # Completed assets already live in architecture-models. Never duplicate them.
    configs={}
    for key,v in m['assets'].items():
        src=ROOT/v['model']['path'];folder='architecture-models' if v['stageId']=='complete' else 'construction-models'
        if folder=='construction-models':shutil.copy2(src,dist/folder/src.name)
        configs[key]={**v,'model':{'url':'../'+folder+'/'+src.name,'triangles':v['model']['triangles']}}
    for f in (ROOT/'art/construction/previews').glob('*.jpg'):shutil.copy2(f,dist/'construction-previews'/f.name)
    routes={k:'construction' if k=='cottage' else 'construction-'+k for k in m['families']}
    for family,v in m['families'].items():
        route=routes[family];(dist/route).mkdir(exist_ok=True)
        scene={'assets':{k:configs[k] for k in v['stages']},'layout':v['layout'],'grade':m['grade'],'gallery':'../construction-gallery/','landmarks':v['landmarks'],'spawnZ':v['landmarks']['lane']['z'],
               'construction':{'family':family,'stageOrder':m['stageOrder'],'entrances':v['entrances']}}
        options='<option value="lane">Village lane</option>'+''.join(f'<option value="{k}">{escape(m["stageInfo"][k]["label"])}</option>' for k in m['stageOrder'])
        title=v['label']+' construction'
        page=template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':'))).replace('Woodland Testing Ground',title).replace('Forest benchmark · Alpha 03','Construction benchmark · Alpha 10D').replace('Walkable woodland test','Walkable six-stage construction yard').replace('Preparing the woodland','Preparing the construction yard').replace('../previews/oak-lod0.jpg',f'../construction-previews/{family}-roof.jpg').replace('Actual oak model used in this test','Actual roof framework model').replace('It Takes a Village — Woodland Test','It Takes a Village — '+title).replace('<button id="reset">Reset position</button>',f'<label for="landmark" style="margin-top:8px">Test location</label><select id="landmark">{options}</select><button id="reset">Reset position</button>')
        (dist/route/'index.html').write_text(page)
    style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
    first=next(iter(m['families']))
    first_key=m['families'][first]['stages'][0];item=configs[first_key]
    def card(k):
        v=configs[k];return f'<article><img loading="lazy" src="../construction-previews/{k}.jpg" alt="{escape(v["label"])} rendered from GLB"><div><h2>{escape(v["label"])}</h2><p>{escape(v["description"])}</p><p>{v["model"]["triangles"]:,} triangles</p><a href="{escape(v["model"]["url"])}" download>GLB model</a></div></article>'
    groups=''.join(f'<h2>{escape(v["label"])}</h2><a href="../{routes[k]}/">Explore this construction yard</a><main>'+''.join(card(x) for x in v['stages'])+'</main>' for k,v in m['families'].items())
    options=''.join(f'<option value="{k}">{escape(v["label"])}</option>' for k,v in m['families'].items())
    # Only the data needed by the image-stage inspector; model identity comes from manifest.
    inspector={k:{'route':'../'+routes[k]+'/','stages':[{'name':configs[a]['label'],'description':configs[a]['description'],'image':'../construction-previews/'+a+'.jpg','model':configs[a]['model']['url'],'triangles':configs[a]['model']['triangles']} for a in v['stages']]} for k,v in m['families'].items()}
    css='''
    section{max-width:1040px;margin:auto;padding:0 18px}section>h2{font:500 25px Georgia;margin:24px 0 12px}main{padding:10px 0 24px}article img{aspect-ratio:820/700;object-fit:contain}article p{font-size:14px;line-height:1.45}article a{font-size:14px;padding:10px;margin-top:12px}nav{display:flex;gap:8px;flex-wrap:wrap}
    .inspect{border:1px solid #5d705c;border-radius:12px;background:#26392c;overflow:hidden;margin:6px 0 24px}
    .inspect img{width:100%;aspect-ratio:820/700;max-height:500px;object-fit:contain;display:block;background:#3e5142}
    .inspect .body{padding:16px}.inspect h2{font:500 23px Georgia;margin:12px 0 6px}.inspect p{font-size:16px;line-height:1.5;margin:6px 0}
    .inspect label{font-size:14px;display:block;margin:8px 0}.inspect select{font:inherit;width:100%;padding:12px;border:1px solid #789273;border-radius:8px;background:#19291f;color:#eef3e9}
    .inspect input{width:100%;accent-color:#a5bc8a;height:30px;margin:5px 0}
    .controls{display:flex;align-items:center;gap:12px;margin:5px 0 12px}.controls button{font:inherit;flex:1;min-height:44px;background:#344938;color:#ecf1e2;border:1px solid #789273;border-radius:8px}.controls button:disabled{opacity:.45}
    .inspect .links{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}.links a{min-height:44px}
    @media(max-width:580px){main{grid-template-columns:1fr}}
    '''
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Construction stages — Alpha 10D</title><style>'''+style+css+'''</style>
    <header><div><h1>Construction stages</h1><p>Alpha 10D · From marked ground to completed building</p></div><nav><a href="../">Asset studio</a></nav></header><section>
    <div class="inspect"><img id="stage-image" src="../construction-previews/'''+first_key+'''.jpg" alt="Marked-out blueprint, model render"><div class="body">
    <label for="building">Building</label><select id="building">'''+options+'''</select><label for="stage">Construction stage</label>
    <input id="stage" type="range" min="0" max="'''+str(len(m['stageOrder'])-1)+'''" step="1" value="0">
    <div class="controls"><button id="prev" type="button" disabled>Previous stage</button><button id="next" type="button">Next stage</button></div>
    <h2 id="stage-name" aria-live="polite">'''+escape(item['label'])+'''</h2><p id="stage-desc">'''+escape(item['description'])+'''</p><p id="triangles">'''+f'{item["model"]["triangles"]:,} triangles'+'''</p>
    <div class="links"><a id="stage-download" href="'''+escape(item['model']['url'])+'''" download>Download GLB</a><a id="yard-link" href="../construction/">Explore construction yard</a></div>
    </div></div>'''+groups+'''</section>
    <script id="construction-data" type="application/json">'''+json.dumps(inspector,separators=(',',':')).replace('</','<\\/')+'''</script><script>
    const data=JSON.parse(document.getElementById('construction-data').textContent);
    const get=id=>document.getElementById(id),building=get('building'),stage=get('stage');
    function update(){const family=data[building.value],index=Number(stage.value),s=family.stages[index];get('stage-image').src=s.image;get('stage-image').alt=s.name+', rendered GLB';get('stage-name').textContent=(index+1)+' of '+family.stages.length+' · '+s.name;get('stage-desc').textContent=s.description;get('triangles').textContent=s.triangles.toLocaleString()+' triangles';get('stage-download').href=s.model;get('yard-link').href=family.route;get('prev').disabled=index===0;get('next').disabled=index===family.stages.length-1;stage.setAttribute('aria-valuetext',s.name);}
    stage.addEventListener('input',update);building.addEventListener('change',update);get('prev').addEventListener('click',()=>{stage.value=Math.max(0,Number(stage.value)-1);update()});get('next').addEventListener('click',()=>{stage.value=Math.min(data[building.value].stages.length-1,Number(stage.value)+1);update()});update();
    </script></html>'''
    (dist/'construction-gallery/index.html').write_text(page)
    studio=dist/'index.html';s=studio.read_text()
    if 'href="construction-gallery/"' not in s:
        s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="construction-gallery/">Construction Stages</a><a href="construction/">Construction Yard</a>',1)
    studio.write_text(s)
