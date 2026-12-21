"""Add animated NPC yard to a built Asset Studio without changing older routes."""
import json,re,hashlib,shutil,sys,math
from html import escape
from pathlib import Path
from build_animation import ROOT,read_glb
from build_npc_ages import Shape
import numpy as np
from pilot_gait import walk_parameters
from types import SimpleNamespace
PACKS=[('art/npc-individuality','character-individuality'),('art/npc-ages','character-ages')]
def replace_once(s,old,new):
    assert s.count(old)==1,(old,s.count(old))
    return s.replace(old,new,1)
def build(dist):
    dist=Path(dist);out=dist/'npc-motion';out.mkdir(exist_ok=True)
    base=(dist/'forest/index.html').read_text()
    # Use the same built terrain, environment and input code as the existing
    # studio, not a duplicate walk/controller implementation.
    assets={}
    masters=json.loads((ROOT/'art/character-pilot/manifest.json').read_text())['assets']
    landmarks=json.loads((ROOT/'art/npc-behavior/grip-landmarks.json').read_text())
    profiles=json.loads((ROOT/'art/npc-ages/recipes.json').read_text())['profiles']
    def hand_landmarks(v):
        out={name:v['anchors'][name] for name in ('palm.L','palm.R','wrist.L','wrist.R')}
        master=masters[v['master']]
        if v.get('age'):
            shape=Shape(master,profiles[v['age']],v['height'],v['age'])
            transform=lambda p:shape(np.array([p]))[0]
        else:transform=lambda p:np.array(p)*np.array(v['scale'])
        for name,p in landmarks[v['master']].items():
            if not name.startswith('finger.'):continue
            q=transform(p);side=name.split('.')[1];palm=np.array(out['palm.'+side]);h=v['height']
            # Same rest-hand pre-curl as the relaxed NPC asset.
            u=np.clip((palm[1]-q[1])/(h*.052),0,1)
            q[0]=palm[0]+(q[0]-palm[0])*(1-.14*u*u);q[1]+=h*.007*u*u;q[2]+=h*.018*u*u
            out[name]=q.tolist()
        return out
    relaxed=json.loads((ROOT/'art/npc-relaxed/manifest.json').read_text())['assets']
    for pack,route in PACKS:
        m=json.loads((ROOT/pack/'manifest.json').read_text())
        for k,v in m['assets'].items():
            lods=[]
            for l in relaxed[k]['lods']:
                p=ROOT/l['path'];expected=l['sha256'];assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
                hosted=dist/route/'models'/p.name;hosted.parent.mkdir(parents=True,exist_ok=True)
                if hosted.exists():
                    previous=hashlib.sha256(hosted.read_bytes()).hexdigest()
                    assert previous in (l['sourceSha256'],expected),('unexpected hosted model',hosted,previous)
                    if previous!=expected:shutil.copy2(p,hosted)
                else:shutil.copy2(p,hosted)
                assert hashlib.sha256(hosted.read_bytes()).hexdigest()==expected
                d,b=read_glb(p);im=d['images'][0];view=d['bufferViews'][im['bufferView']];off=view.get('byteOffset',0)
                atlas=hashlib.sha256(b[off:off+view['byteLength']]).hexdigest()
                lods.append({'url':f'../{route}/models/{p.name}','triangles':l['triangles'],'sha256':expected,'atlas':atlas})
            duration=(m['clips'][k] if k in m['clips'] else m['clips'])['walk']['seconds']
            stride=walk_parameters(SimpleNamespace(height=v['height'],female=v['gender']=='female'))
            age=v.get('age');step=1
            if age:step=json.loads((ROOT/pack/'recipes.json').read_text())['profiles'][age]['step']
            speed=2*stride['stride']*step/(stride['stance']*duration)
            assets[k]={'label':v['label'],'gender':v['gender'],'height':v['height'],'lods':lods,'walkDuration':duration,'walkSpeed':speed,'anchors':hand_landmarks(v)}
    # A level demonstration yard surrounded by the existing forest and two
    # authentic cottages. Character placements remain non-solid exhibits.
    cottage=json.loads((ROOT/'art/architecture/manifest.json').read_text())['buildings']['cottage']
    model=cottage['model'];p=ROOT/model['path'];q=dist/'architecture-models'/p.name;q.parent.mkdir(exist_ok=True)
    if not q.exists():shutil.copy2(p,q)
    scene={'assets':{'cottage':{**cottage,'model':{'url':'../architecture-models/'+p.name,'triangles':model['triangles']}}},
      'layout':[{'asset':'cottage','x':-13,'z':-9,'yaw':.16},{'asset':'cottage','x':13,'z':-9,'yaw':-.16}],
      'spawnZ':14,'spawnX':0,'grade':{'x':0,'z':0,'width':38,'depth':42,'height':0,'blend':4},
      'gallery':'../character-ages/','npc':assets}
    # Stations and goals are authored together, using the exact existing
    # equipment assets and their shared collider definitions.
    cfg=json.loads((ROOT/'art/npc-behavior/recipes.json').read_text())
    equipment=json.loads((ROOT/'art/equipment/manifest.json').read_text())['assets']
    def add_equipment(key,x,z,yaw,elevation=0):
        a=equipment[key];model=a['model'];src=ROOT/model['path'];q=dist/'equipment-models'/src.name;q.parent.mkdir(exist_ok=True)
        if not q.exists():shutil.copy2(src,q)
        assert hashlib.sha256(q.read_bytes()).hexdigest()==model['sha256']
        scene['assets'][key]={**a,'model':{'url':'../equipment-models/'+src.name,'triangles':model['triangles']}}
        scene['layout'].append({'asset':key,'x':x,'z':z,'yaw':yaw,'elevation':elevation,'grounding':False})
    props={}
    def item_info(key):
        a=equipment[key];model=a['model'];src=ROOT/model['path'];q=dist/'equipment-models'/src.name;q.parent.mkdir(exist_ok=True)
        if not q.exists():shutil.copy2(src,q)
        assert hashlib.sha256(q.read_bytes()).hexdigest()==model['sha256']
        d,b=read_glb(src)
        atlases=[]
        for im in d['images']:
            view=d['bufferViews'][im['bufferView']];off=view.get('byteOffset',0)
            atlases.append(hashlib.sha256(b[off:off+view['byteLength']]).hexdigest())
        props[key]={'url':'../equipment-models/'+src.name,'triangles':model['triangles'],'bounds':a['bounds'],'grip':a.get('grip'),'atlases':atlases,'carry': 'one-hand' if key=='berries' else 'two-hand','gripRadius':.018 if key=='hammer' else .0}
    # A pair of shared delivery benches, each with individually assigned
    # resource positions. Each station's finite item shuttles between
    # its source surface and its dedicated delivery surface.
    depot=[(-8,-10.9,math.pi/2),(8,-10.9,-math.pi/2)]
    for x,z,yaw in depot:add_equipment('workbench',x,z,yaw)
    resource_index=[0,0]
    for station in cfg['stations']:
        x,z,yaw=station['x'],station['z'],station['yaw'];add_equipment(station['asset'],x,z,yaw)
        station.update(goalX=x+math.sin(yaw)*station['offset'],goalZ=z+math.cos(yaw)*station['offset'],goalYaw=yaw+math.pi)
        key=station.get('prop')
        if key:
            item_info(key);kind='tool' if equipment[key]['kind']=='handheld' else 'resource'
            near=.22 if kind=='tool' else .58
            station.update(item=key,itemKind=kind,carry=props[key]['carry'],source={'x':x+math.sin(yaw)*near,'z':z+math.cos(yaw)*near,'y':station['propHeight'],'yaw':yaw+math.pi,'goalX':station['goalX'],'goalZ':station['goalZ'],'goalYaw':station['goalYaw']})
            if kind=='resource':
                side=0 if x<0 else 1;dx,dz,dyaw=depot[side];slot=resource_index[side];zdelta=(slot-1)*.93;resource_index[side]+=1
                station['delivery']={'x':dx+math.sin(dyaw)*.58,'z':dz+zdelta,'y':.96,'yaw':dyaw+math.pi,'goalX':dx+math.sin(dyaw)*1.06,'goalZ':dz+zdelta,'goalYaw':dyaw+math.pi}
    scene['activities']=cfg;scene['props']=props
    page=re.sub(r'(<script id="scene-data" type="application/json">).*?(</script>)',lambda m:m[1]+json.dumps(scene,separators=(',',':'))+m[2],base,count=1,flags=re.S)
    for a,b in [('It Takes a Village — Woodland Test','It Takes a Village — Animated NPC Yard'),('Woodland Testing Ground','Animated NPC Yard'),('Forest benchmark · Alpha 03','NPC motion benchmark · Alpha 11E.15c'),('Walkable woodland test','Animated villager motion test'),('Preparing the woodland','Preparing the NPC yard'),('../previews/oak-lod0.jpg','../character-ages/previews/lineup.jpg'),('Actual oak model used in this test','Actual character lineup'),('Loading reusable environment assets. The first load may take a moment.','Loading the actual rigged characters and environment. The first load may take a moment.'),('>Tree Studio</a>','>Asset Studio</a>')]:
        page=page.replace(a,b)
    page=replace_once(page,'</style>','''#setting{max-width:260px;max-height:55dvh;overflow:auto}#setting summary{cursor:pointer;font-size:14px;padding:8px 0;color:#e4e8d7}#setting .row{display:flex;gap:6px}#setting .row select{min-width:0;flex:1}#setting label{font-size:13px;margin:4px 0}#setting select{min-height:42px}#setting .sub{font-size:12px;color:#c6d6c0;margin:5px 0}#stock-rows .stock-row{display:flex;justify-content:space-between;gap:8px;padding:4px 0;border-bottom:1px solid #ffffff22;font-size:14px}#hud{max-width:46vw}@media(orientation:landscape) and (max-height:650px){#hud{left:auto;right:12px;top:76px;font-size:11px;line-height:1.24;max-height:27dvh;overflow:auto}#setting{max-height:65dvh}}#controls{align-items:end}@media(max-height:650px){#setting{max-height:51dvh;padding:8px}#hud{font-size:12px}}@media(max-width:430px){#setting{width:205px}#move{width:106px;height:106px;margin:0 0 8px}}#overlay .loader{flex-shrink:0}</style>''')
    # Keep original woodland controls accessible but collapsed by default.
    start=page.index('<div id="setting">')+len('<div id="setting">');end=page.index('<button id="reset">',start)
    original=page[start:end].replace('value="160" selected','value="160"').replace('value="80"','value="80" selected').replace('value="1800" selected','value="1800"').replace('value="700"','value="700" selected')
    opts=''.join(f'<option value="{escape(k)}">{escape(v["label"])}</option>' for k,v in assets.items())
    new=f'''<details id="stock-panel"><summary id="stock-summary">Village storage · 0 / {cfg['storage']['capacity']}</summary><div id="stock-rows" aria-live="off"></div><p class="sub">Source supplies are finite.</p><button id="stock-reset" type="button">Restart production</button></details><label for="npc-focus">Inspect character</label><select id="npc-focus"><option value="">All villagers</option>{opts}</select><label for="npc-count">Population</label><select id="npc-count"><option value="1">1</option><option value="6">6</option><option value="11" selected>11 · unique</option><option value="22">22</option><option value="44">44 · stress test</option></select><div class="row"><select aria-label="Animation" id="npc-clip"><option value="routine">Daily activities</option><option value="wander">Wander</option><option value="turn">Turn drill</option><option value="walk">Walk in place</option><option value="idle">Idle</option></select><select aria-label="Model detail" id="npc-lod"><option value="auto">Auto LOD</option><option value="near">Near LOD</option><option value="far">Far LOD</option></select></div><label for="npc-hair">Hair colour</label><select id="npc-hair"><option value="auto">Natural variation</option><option value="black">Black</option><option value="darkBrown">Dark brown</option><option value="chestnut">Chestnut</option><option value="auburn">Auburn / red</option><option value="blonde">Golden blonde</option><option value="ashBlonde">Ash blonde</option><option value="grey">Grey</option><option value="silver">Silver</option></select><label style="display:flex;align-items:center;gap:7px"><input type="checkbox" id="npc-natural" checked> Natural gestures</label><button id="npc-pause" style="width:100%;margin-top:6px">Pause motion</button><p class="sub">Daily activities or animation tests · drag to look</p><details><summary>Environment load</summary>{original}</details>'''
    page=page[:start]+new+page[end:]
    page=replace_once(page,'<script>\n\'use strict\';','<script src="npc_skinning.js"></script><script src="npc_locomotion.js"></script><script src="npc_expression.js"></script><script src="npc_grip.js"></script><script src="npc_items.js"></script><script src="npc_economy.js"></script><script src="npc_contact.js"></script><script src="npc_behavior.js"></script><script src="npc_motion_pass.js"></script><script>\n\'use strict\';')
    # Existing render context and texture loader are used; static controls and
    # render pipeline do not change outside this generated route.
    page=replace_once(page,'coverDensity=1800,density=160,px=pathX(SCENE.spawnZ??32)','coverDensity=700,density=80,px=SCENE.spawnX??pathX(SCENE.spawnZ??32)')
    page=page.replace('px=pathX(pz);','px=SCENE.spawnX??pathX(pz);')
    page=replace_once(page,"let last=performance.now(),fps=0,hudTick=0,footY=",'''let npc;try{npc=createNpcPass(gl,SCENE.npc,tex,SCENE.props)}catch(e){fail("NPC renderer could not initialize. Open the rendered gallery instead.");throw e}
let npcCount=11,npcFocus='',npcClip='routine',npcLod='auto',npcHair='auto',npcNatural=true,npcPaused=false,npcClock=0,npcActors=NpcLocomotion.initialize(npc.layout(npcCount,npcFocus),SCENE.npc);
let routines=NpcBehavior.create(npcActors,SCENE.activities);
const npcSelect=document.getElementById('npc-count'),npcFocusSelect=document.getElementById('npc-focus');
function rebuildActors(resetStock=false){const previous=resetStock?null:routines.economy;routines.dispose();npcActors=NpcLocomotion.initialize(npc.layout(npcCount,npcFocus),SCENE.npc);routines=NpcBehavior.create(npcActors,SCENE.activities,previous);npcSelect.disabled=!!npcFocus;updateStockPanel()}
npcSelect.onchange=e=>{npcCount=Number(e.target.value);rebuildActors()};
npcFocusSelect.onchange=e=>{npcFocus=e.target.value;rebuildActors();if(npcFocus){px=0;pz=8.4;yaw=0;pitch=-.13;footY=surfaceHeight(px,pz);camY=footY+1.7}else{baseReset()}};
document.getElementById('npc-clip').onchange=e=>{npcClip=e.target.value;npcClock=0;rebuildActors()};document.getElementById('npc-lod').onchange=e=>npcLod=e.target.value;
document.getElementById('npc-natural').onchange=e=>npcNatural=e.target.checked;
document.getElementById('npc-hair').onchange=e=>npcHair=e.target.value;
document.getElementById('npc-pause').onclick=e=>{npcPaused=!npcPaused;e.currentTarget.textContent=npcPaused?'Resume motion':'Pause motion'};
function updateStockPanel(){const s=routines.economy.snapshot(), labels=SCENE.activities.storage.resources;
 const summary='Village storage · '+s.used+' / '+s.capacity;
 const title=document.getElementById('stock-summary');if(title.textContent!==summary)title.textContent=summary;
 const rows=SCENE.activities.stations.map(st=>{const p=st.production;return '<div class="stock-row"><span>'+labels[p.output]+'</span><strong>'+s.stock[p.output]+'</strong></div><div class="sub">'+st.label+': '+s.supply[st.id]+' batches left'+(s.jobs[st.id]==='full'?' · storage full':s.jobs[st.id]==='empty'?' · supplies depleted':'')+'</div>'}).join('');
 const panel=document.getElementById('stock-rows');if(panel.innerHTML!==rows)panel.innerHTML=rows;
}
function routineHUD(){const s=routines.stats();return s.working+' working · '+s.resting+' resting<br>'+(s.traveling-npcActors.filter(a=>a.waitingForSpace&&a.activity?.state.startsWith('to-')).length)+' traveling · '+(s.waiting+npcActors.filter(a=>a.waitingForSpace).length)+' waiting<br>'+s.carrying+' carrying · '+s.transfers+' deliveries<br>'+routines.economy.snapshot().used+' units in storage<br>'+s.chatting+' chatting · '+s.completed+' activities finished<br>'+(npcFocus&&npcActors[0].activity?.slot?SCENE.activities.stations.find(a=>a.id===npcActors[0].activity.slot)?.label||'Taking a break':'')+(npcFocus?'<br>':'')}
const baseReset=document.getElementById('reset').onclick;
document.getElementById('reset').onclick=()=>{baseReset();npcFocus='';npcFocusSelect.value='';rebuildActors();npcClock=0};
document.getElementById('stock-reset').onclick=()=>{rebuildActors(true);npcClock=0};
let last=performance.now(),fps=0,hudTick=0,footY=''')
    page=replace_once(page,'if(now-hudTick>350){hud.innerHTML=',"""if(!npcPaused){npcClock+=dt;if(npcClip==='routine'){routines.update(dt);NpcLocomotion.advance(npcActors,dt,(x,z)=>blocked(x,z,surfaceHeight(x,z)),false,routines.goal)}else if(npcClip==='turn'||(npcClip==='wander'&&!npcFocus))NpcLocomotion.advance(npcActors,dt,(x,z)=>blocked(x,z,surfaceHeight(x,z)),npcClip==='turn');}
const npcStats=npc.draw({actors:npcActors,eye,vp,time:npcClock,clip:npcClip==='turn'||npcClip==='routine'?'wander':npcFocus&&npcClip==='wander'?'walk':npcClip,lodMode:npcLod,ground:surfaceHeight,yaw,previousProgram:program,hairOverride:npcHair,natural:npcNatural,activities:npcClip==='routine',itemLedger:routines.items});
triangles+=npcStats.triangles;draws+=npcStats.draws;
if(now-hudTick>350){updateStockPanel();hud.innerHTML=""")
    page=replace_once(page,"+' FPS</strong><br>'+visible", "+' FPS</strong><br>'+npcStats.actors+' / '+npcActors.length+' villagers submitted<br>'+npcStats.near+' near · '+npcStats.far+' far<br>'+Math.round(npcStats.triangles/1000)+'k NPC triangles<br>'+npcStats.draws+' NPC draws<br>'+(npcClip==='routine'?routineHUD():'')+visible")
    page=replace_once(page,"groundTexture=await loadGroundMaterials();document.getElementById('bar').style.width='100%';","groundTexture=await loadGroundMaterials();document.getElementById('loading').textContent='Loading rigged villagers…';await npc.loadAll((done,total)=>{document.getElementById('bar').style.width=(done/total*100)+'%'});document.getElementById('bar').style.width='100%';")
    for name in ('npc_skinning.js','npc_locomotion.js','npc_expression.js','npc_grip.js','npc_items.js','npc_economy.js','npc_contact.js','npc_behavior.js','npc_motion_pass.js'):shutil.copy2(ROOT/'tools'/name,out/name)
    (out/'index.html').write_text(page)
    if (dist/'index.html').exists():
        home=dist/'index.html';s=home.read_text().replace('Animated NPC Yard 11E.15b</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.15a</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.15</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.14a</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.14</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.8</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.8a</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.9</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.10</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.11</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.12</a>','Animated NPC Yard 11E.15c</a>').replace('Animated NPC Yard 11E.13</a>','Animated NPC Yard 11E.15c</a>')
        if 'href="npc-motion/"' not in s:
            s=replace_once(s,'<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="npc-motion/">Animated NPC Yard 11E.15c</a>')
        home.write_text(s)
    return assets
if __name__=='__main__':print('NPC motion assets',len(build(Path(sys.argv[1]))))
