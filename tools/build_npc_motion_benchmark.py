"""Add animated NPC yard to a built Asset Studio without changing older routes."""
import json,re,hashlib,shutil,sys
from html import escape
from pathlib import Path
from build_animation import ROOT,read_glb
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
            assets[k]={'label':v['label'],'height':v['height'],'lods':lods,'walkDuration':duration,'walkSpeed':speed}
    # A level demonstration yard surrounded by the existing forest and two
    # authentic cottages. Character placements remain non-solid exhibits.
    cottage=json.loads((ROOT/'art/architecture/manifest.json').read_text())['buildings']['cottage']
    model=cottage['model'];p=ROOT/model['path'];q=dist/'architecture-models'/p.name;q.parent.mkdir(exist_ok=True)
    if not q.exists():shutil.copy2(p,q)
    scene={'assets':{'cottage':{**cottage,'model':{'url':'../architecture-models/'+p.name,'triangles':model['triangles']}}},
      'layout':[{'asset':'cottage','x':-13,'z':-9,'yaw':.16},{'asset':'cottage','x':13,'z':-9,'yaw':-.16}],
      'spawnZ':14,'spawnX':0,'grade':{'x':0,'z':0,'width':38,'depth':42,'height':0,'blend':4},
      'gallery':'../character-ages/','npc':assets}
    page=re.sub(r'(<script id="scene-data" type="application/json">).*?(</script>)',lambda m:m[1]+json.dumps(scene,separators=(',',':'))+m[2],base,count=1,flags=re.S)
    for a,b in [('It Takes a Village — Woodland Test','It Takes a Village — Animated NPC Yard'),('Woodland Testing Ground','Animated NPC Yard'),('Forest benchmark · Alpha 03','NPC motion benchmark · Alpha 11E.12'),('Walkable woodland test','Animated villager motion test'),('Preparing the woodland','Preparing the NPC yard'),('../previews/oak-lod0.jpg','../character-ages/previews/lineup.jpg'),('Actual oak model used in this test','Actual character lineup'),('Loading reusable environment assets. The first load may take a moment.','Loading the actual rigged characters and environment. The first load may take a moment.'),('>Tree Studio</a>','>Asset Studio</a>')]:
        page=page.replace(a,b)
    page=replace_once(page,'</style>','''#setting{max-width:260px;max-height:55dvh;overflow:auto}#setting summary{cursor:pointer;font-size:14px;padding:8px 0;color:#e4e8d7}#setting .row{display:flex;gap:6px}#setting .row select{min-width:0;flex:1}#setting label{font-size:13px;margin:4px 0}#setting select{min-height:42px}#setting .sub{font-size:12px;color:#c6d6c0;margin:5px 0}#hud{max-width:46vw}@media(orientation:landscape) and (max-height:650px){#hud{left:auto;right:12px;top:76px;font-size:11px;line-height:1.24;max-height:27dvh;overflow:auto}#setting{max-height:65dvh}}#controls{align-items:end}@media(max-height:650px){#setting{max-height:51dvh;padding:8px}#hud{font-size:12px}}@media(max-width:430px){#setting{width:205px}#move{width:106px;height:106px;margin:0 0 8px}}#overlay .loader{flex-shrink:0}</style>''')
    # Keep original woodland controls accessible but collapsed by default.
    start=page.index('<div id="setting">')+len('<div id="setting">');end=page.index('<button id="reset">',start)
    original=page[start:end].replace('value="160" selected','value="160"').replace('value="80"','value="80" selected').replace('value="1800" selected','value="1800"').replace('value="700"','value="700" selected')
    opts=''.join(f'<option value="{escape(k)}">{escape(v["label"])}</option>' for k,v in assets.items())
    new=f'''<label for="npc-focus">Inspect character</label><select id="npc-focus"><option value="">All villagers</option>{opts}</select><label for="npc-count">Population</label><select id="npc-count"><option value="1">1</option><option value="6">6</option><option value="11" selected>11 · unique</option><option value="22">22</option><option value="44">44 · stress test</option></select><div class="row"><select aria-label="Animation" id="npc-clip"><option value="wander">Wander</option><option value="turn">Turn drill</option><option value="walk">Walk in place</option><option value="idle">Idle</option></select><select aria-label="Model detail" id="npc-lod"><option value="auto">Auto LOD</option><option value="near">Near LOD</option><option value="far">Far LOD</option></select></div><label for="npc-hair">Hair colour</label><select id="npc-hair"><option value="auto">Natural variation</option><option value="black">Black</option><option value="darkBrown">Dark brown</option><option value="chestnut">Chestnut</option><option value="auburn">Auburn / red</option><option value="blonde">Golden blonde</option><option value="ashBlonde">Ash blonde</option><option value="grey">Grey</option><option value="silver">Silver</option></select><label style="display:flex;align-items:center;gap:7px"><input type="checkbox" id="npc-natural" checked> Natural gestures</label><button id="npc-pause" style="width:100%;margin-top:6px">Pause motion</button><p class="sub">Wander or inspect animation · drag to look</p><details><summary>Environment load</summary>{original}</details>'''
    page=page[:start]+new+page[end:]
    page=replace_once(page,'<script>\n\'use strict\';','<script src="npc_skinning.js"></script><script src="npc_locomotion.js"></script><script src="npc_expression.js"></script><script src="npc_motion_pass.js"></script><script>\n\'use strict\';')
    # Existing render context and texture loader are used; static controls and
    # render pipeline do not change outside this generated route.
    page=replace_once(page,'coverDensity=1800,density=160,px=pathX(SCENE.spawnZ??32)','coverDensity=700,density=80,px=SCENE.spawnX??pathX(SCENE.spawnZ??32)')
    page=page.replace('px=pathX(pz);','px=SCENE.spawnX??pathX(pz);')
    page=replace_once(page,"let last=performance.now(),fps=0,hudTick=0,footY=",'''let npc;try{npc=createNpcPass(gl,SCENE.npc,tex)}catch(e){fail("NPC renderer could not initialize. Open the rendered gallery instead.");throw e}
let npcCount=11,npcFocus='',npcClip='wander',npcLod='auto',npcHair='auto',npcNatural=true,npcPaused=false,npcClock=0,npcActors=NpcLocomotion.initialize(npc.layout(npcCount,npcFocus),SCENE.npc);
const npcSelect=document.getElementById('npc-count'),npcFocusSelect=document.getElementById('npc-focus');
function rebuildActors(){npcActors=NpcLocomotion.initialize(npc.layout(npcCount,npcFocus),SCENE.npc);npcSelect.disabled=!!npcFocus}
npcSelect.onchange=e=>{npcCount=Number(e.target.value);rebuildActors()};
npcFocusSelect.onchange=e=>{npcFocus=e.target.value;rebuildActors();if(npcFocus){px=0;pz=8.4;yaw=0;pitch=-.13;footY=surfaceHeight(px,pz);camY=footY+1.7}else{document.getElementById('reset').onclick()}};
document.getElementById('npc-clip').onchange=e=>{npcClip=e.target.value;npcClock=0;if(npcClip==='turn'||npcClip==='wander')rebuildActors()};document.getElementById('npc-lod').onchange=e=>npcLod=e.target.value;
document.getElementById('npc-natural').onchange=e=>npcNatural=e.target.checked;
document.getElementById('npc-hair').onchange=e=>npcHair=e.target.value;
document.getElementById('npc-pause').onclick=e=>{npcPaused=!npcPaused;e.currentTarget.textContent=npcPaused?'Resume motion':'Pause motion'};
const baseReset=document.getElementById('reset').onclick;
document.getElementById('reset').onclick=()=>{baseReset();npcFocus='';npcFocusSelect.value='';rebuildActors();npcClock=0};
let last=performance.now(),fps=0,hudTick=0,footY=''')
    page=replace_once(page,'if(now-hudTick>350){hud.innerHTML=',"""if(!npcPaused){npcClock+=dt;if(npcClip==='turn'||(npcClip==='wander'&&!npcFocus))NpcLocomotion.advance(npcActors,dt,(x,z)=>blocked(x,z,surfaceHeight(x,z)),npcClip==='turn');}
const npcStats=npc.draw({actors:npcActors,eye,vp,time:npcClock,clip:npcClip==='turn'?'wander':npcFocus&&npcClip==='wander'?'walk':npcClip,lodMode:npcLod,ground:surfaceHeight,yaw,previousProgram:program,hairOverride:npcHair,natural:npcNatural});
triangles+=npcStats.triangles;draws+=npcStats.draws;
if(now-hudTick>350){hud.innerHTML=""")
    page=replace_once(page,"+' FPS</strong><br>'+visible", "+' FPS</strong><br>'+npcStats.actors+' / '+npcActors.length+' villagers submitted<br>'+npcStats.near+' near · '+npcStats.far+' far<br>'+Math.round(npcStats.triangles/1000)+'k NPC triangles<br>'+npcStats.draws+' NPC draws<br>'+visible")
    page=replace_once(page,"groundTexture=await loadGroundMaterials();document.getElementById('bar').style.width='100%';","groundTexture=await loadGroundMaterials();document.getElementById('loading').textContent='Loading rigged villagers…';await npc.loadAll((done,total)=>{document.getElementById('bar').style.width=(done/total*100)+'%'});document.getElementById('bar').style.width='100%';")
    for name in ('npc_skinning.js','npc_locomotion.js','npc_expression.js','npc_motion_pass.js'):shutil.copy2(ROOT/'tools'/name,out/name)
    (out/'index.html').write_text(page)
    if (dist/'index.html').exists():
        home=dist/'index.html';s=home.read_text().replace('Animated NPC Yard 11E.8</a>','Animated NPC Yard 11E.12</a>').replace('Animated NPC Yard 11E.8a</a>','Animated NPC Yard 11E.12</a>').replace('Animated NPC Yard 11E.9</a>','Animated NPC Yard 11E.12</a>').replace('Animated NPC Yard 11E.10</a>','Animated NPC Yard 11E.12</a>').replace('Animated NPC Yard 11E.11</a>','Animated NPC Yard 11E.12</a>')
        if 'href="npc-motion/"' not in s:
            s=replace_once(s,'<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="npc-motion/">Animated NPC Yard 11E.12</a>')
        home.write_text(s)
    return assets
if __name__=='__main__':print('NPC motion assets',len(build(Path(sys.argv[1]))))
