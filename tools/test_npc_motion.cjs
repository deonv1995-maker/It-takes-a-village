const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert/strict');
const skin=require('./npc_skinning.js'),locomotion=require('./npc_locomotion.js'),expression=require('./npc_expression.js'),behavior=require('./npc_behavior.js'),items=require('./npc_items.js'),economy=require('./npc_economy.js'),contact=require('./npc_contact.js'),grip=require('./npc_grip.js');
const root=path.resolve(process.argv[2]),dir=path.join(root,'npc-motion'),html=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const ids=['forest-data','vegetation-data','ground-data','scene-data'];
const data=Object.fromEntries(ids.map(id=>[id,html.match(new RegExp('<script id="'+id+'" type="application/json">([\\s\\S]*?)</script>'))[1]]));
const scene=JSON.parse(data['scene-data']),models=scene.npc;
// Verify deterministic crowd locomotion independently of the WebGL mock.
const actors=Array.from({length:44},(_,i)=>({key:Object.keys(models)[i%11],x:(i%6-2.5)*2.05,z:6-Math.floor(i/6)*2.7,yaw:0,phase:(i%4)*.25}));
locomotion.initialize(actors,models);const start=actors.map(a=>[a.x,a.z]);
let forwardCount=0;
for(let frame=0;frame<900;frame++){
 const previous=actors.map(a=>[a.x,a.z,a.yaw]);
 locomotion.advance(actors,1/60,(x,z)=>Math.hypot(x-2,z-2)<.8);
 for(let i=0;i<actors.length;i++){const a=actors[i];assert(Number.isFinite(a.yaw)&&a.blend>=0&&a.blend<=1&&a.turnBlend>=0&&a.turnBlend<=1&&Math.abs(a.turnRate)<=2.5+1e-7);
  const [x,z,oldYaw]=previous[i],dx=a.x-x,dz=a.z-z,d=Math.hypot(dx,dz);if(d>1e-7){forwardCount++;assert((dx*Math.sin(a.yaw)+dz*Math.cos(a.yaw))/d>.99999,'no lateral sliding');}
  const delta=Math.atan2(Math.sin(a.yaw-oldYaw),Math.cos(a.yaw-oldYaw));assert(Math.abs(delta)<=2.5/60+1e-6,'bounded turn rate');for(let j=i+1;j<actors.length;j++)assert(Math.hypot(a.x-actors[j].x,a.z-actors[j].z)>=.60-1e-6);}
}
assert(actors.filter((a,i)=>Math.hypot(a.x-start[i][0],a.z-start[i][1])>.25).length>=38);
assert(forwardCount>1000);
const drill=locomotion.initialize([{key:'woodcutter',x:0,z:0,yaw:0,phase:0}],models),a=drill[0],oldTime=a.walkTime;let maxBlend=0,turned=0;
for(let i=0;i<720;i++){const before=a.yaw;locomotion.advance(drill,1/60,()=>false,true);assert.equal(a.x,0);assert.equal(a.z,0);turned+=Math.abs(Math.atan2(Math.sin(a.yaw-before),Math.cos(a.yaw-before)));maxBlend=Math.max(maxBlend,a.turnBlend);}
assert(turned>Math.PI*2&&maxBlend>.8&&a.walkTime>oldTime+a.walkDuration&&a.drillIndex>=4,'turn steps and repeated turn test');
console.log('44-actor forward-only steering, angular cap and turn drill passed');
// An occupied goal must not cause repeated orbiting. It resumes after vacancy;
// an unassigned blocker can yield without modifying a reserved job.
const queue=locomotion.initialize([{key:'woodcutter',x:0,z:0,yaw:0,phase:0},{key:'blacksmith',x:0,z:1.8,yaw:0,phase:0}],models);
const goal={x:0,z:1.8,yaw:0};let traveled=0,sawQueue=false;
for(let frame=0;frame<120;frame++){const z=queue[0].z,x=queue[0].x;locomotion.advance(queue,.05,()=>false,false,a=>a===queue[0]?goal:goal);traveled+=Math.hypot(queue[0].z-z,queue[0].x-x);sawQueue||=queue[0].waitingForSpace;}
assert(sawQueue&&traveled<.02,'blocked goal waits instead of circling');
queue[1].x=3;
for(let frame=0;frame<180;frame++)locomotion.advance(queue,.05,()=>false,false,a=>a===queue[0]?goal:{x:3,z:1.8,yaw:0});
assert(queue[0].arrived,'worker resumes when destination clears');
const yielding=locomotion.initialize([{key:'woodcutter',x:0,z:0,yaw:0,phase:0},{key:'blacksmith',x:0,z:1.8,yaw:0,phase:0}],models);
for(let frame=0;frame<240;frame++)locomotion.advance(yielding,.05,()=>false,false,a=>a===yielding[0]?goal:null);
assert(yielding[0].arrived&&Math.hypot(yielding[1].x,yielding[1].z-1.8)>.72,'idle blocker yields');
console.log('Occupied goal queue, resume and idle blocker yield passed');
const obstacle=(x,z)=>Math.hypot(x,z-2)<1.0,detour=locomotion.initialize([{key:'woodcutter',x:0,z:0,yaw:0,phase:0}],models),destination={x:0,z:4,yaw:0};
assert(locomotion.findBypass(detour[0],obstacle,0,4).length>0,'static rock bypass');
for(let frame=0;frame<360&&!detour[0].arrived;frame++){locomotion.advance(detour,.05,obstacle,false,()=>destination);assert(!obstacle(detour[0].x,detour[0].z));}
assert(detour[0].arrived,'recover from rock route');


const first=expression.style('woodcutter',0),second=expression.style('woodcutter',11);
assert.deepEqual(first,expression.style('woodcutter',0));assert.notDeepEqual(first,second);
const e0=expression.sample(first,1,.3,1),e1=expression.sample(first,2.3,1.3,1);
assert.notDeepEqual(e0,e1,'successive strides do not repeat exactly');
assert.notDeepEqual(e0,expression.sample(second,1,.3,1),'same NPC model has individual movement');
for(let i=0;i<44;i++){
 const style=expression.style(actors[i].key,i);let previous=null,events=0;
 for(let j=0;j<1200;j++){
  const t=j/60,rot=expression.sample(style,t,t/.98,1,1);
  const flat=Object.values(rot).flat();assert(flat.every(Number.isFinite)&&Math.max(...flat.map(Math.abs))<20);
  if(previous)assert(Math.max(...flat.map((v,k)=>Math.abs(v-previous[k])))<3,'no framewise jumps');
  previous=flat;if(expression.gesture(style,t).amp>.5)events++;
 }
 assert(events>0,'individual intermittent gestures');
}
console.log('Expression variation, duration and continuity passed');
// Test purposeful activities using actual configured goals and asset collision extents.
const act=scene.activities;assert.equal(act.stations.length,6);
// Unit-level economy: output-space reservation, cancellation, duplicate prevention,
// withdrawal and source depletion; no dependency on actor or renderer.
const ec=economy.create({...act,storage:{...act.storage,capacity:2},stations:act.stations.map(st=>({...st,production:{...st.production,supply:1}}))});
assert(ec.reserve('timber',0));assert(!ec.reserve('timber',1));assert(!ec.reserve('metal',1),'reserved output capacity');assert.equal(ec.snapshot().used,0);
assert(!ec.commit('timber',1));assert(ec.cancel('timber',0));assert.equal(ec.snapshot().promised,0);assert.equal(ec.remaining('timber'),1);
assert(ec.reserve('metal',1));assert(ec.commit('metal',1));assert(!ec.commit('metal',1));assert.equal(ec.snapshot().stock.fittings,2);assert.equal(ec.status('metal'),'empty');assert.equal(ec.status('timber'),'full');
assert(!ec.withdraw('fittings',3));assert(ec.withdraw('fittings',1));assert(ec.reserve('timber',0));assert(ec.commit('timber',0));assert.equal(ec.snapshot().used,2);assert.equal(ec.remaining('timber'),0);assert.equal(ec.snapshot().produced.fittings,2);
console.log('Storage reservations, cancel, commit, capacity, depletion and withdrawal passed');
const block=(x,z)=>scene.layout.some(t=>{
 const cs=Math.cos(t.yaw),sn=Math.sin(t.yaw),dx=x-t.x,dz=z-t.z,u=dx*cs-dz*sn,v=dx*sn+dz*cs;
 return (scene.assets[t.asset].colliders||[]).some(b=>Math.abs(u-b.x)<b.halfX+.30&&Math.abs(v-b.z)<b.halfZ+.30);
});
for(const st of act.stations){for(const surface of [st.source,st.delivery].filter(Boolean))assert(!block(surface.goalX,surface.goalZ),'unblocked item goal '+st.id);}
const ledger=items.create(act), sample=[...ledger.items.values()].find(i=>i.kind==='resource');
assert.equal(ledger.items.size,6);assert(ledger.reserve(sample.id,0));assert(!ledger.reserve(sample.id,1));assert(!ledger.pickup(sample.id,1));assert(ledger.pickup(sample.id,0));assert(!ledger.pickup(sample.id,0));
assert(ledger.put(sample.id,0));assert.equal(sample.place,'delivery');ledger.release(sample.id,0);assert(ledger.reserve(sample.id,1));assert(ledger.pickup(sample.id,1));ledger.release(sample.id,1);assert.equal(sample.place,'delivery');assert(!sample.held);assert.equal(sample.owner,null);
for(const n of [11,44]){
 const crowd=locomotion.initialize(Array.from({length:n},(_,i)=>({key:Object.keys(models)[i%11],x:(i%6-2.5)*2.05,z:6-Math.floor(i/6)*2.7,yaw:0,phase:(i%4)*.25})),models);
 const tasks=behavior.create(crowd,act),visited=new Set();let sawRest=false;
 for(let frame=0;frame<4800;frame++){
  tasks.update(.05);locomotion.advance(crowd,.05,block,false,tasks.goal);
  const reserved=new Set();
  for(const item of tasks.items.items.values()){assert.equal(item.owner,tasks.reserved.get(item.id)??null);assert(!item.held||item.owner!==null);}
  assert.equal(tasks.items.items.size,6);
  const inventory=tasks.economy.snapshot();assert(inventory.used>=0&&inventory.used+inventory.promised<=inventory.capacity);
  for(const st of act.stations){const recipe=st.production;assert(inventory.supply[st.id]>=0);
   assert.equal(inventory.produced[recipe.output],(recipe.supply-inventory.supply[st.id])*recipe.quantity,'conservation '+st.id);
   const owner=tasks.economy.owner(st.id);if(owner!==undefined)assert.equal(tasks.reserved.get(st.id),owner);
  }
  for(const a of crowd){const state=a.activity;if(state.slot){assert(!reserved.has(state.slot));reserved.add(state.slot);assert.equal(tasks.reserved.get(state.slot),state.id);}
   if(state.state==='working'){visited.add(state.slot);assert(state.roles.includes(state.slot));assert(Math.hypot(a.x-state.goal.x,a.z-state.goal.z)<.16);}
   if(state.state==='resting')sawRest=true;
   if(a.key==='village-child'||a.key.startsWith('elder'))assert(state.completed===0&&state.state!=='working');
   const ov=behavior.overlay(state,frame*.05);if(ov)assert(Object.values(ov).flat().every(Number.isFinite));
  }
 }
 assert(visited.size>=5&&sawRest&&tasks.stats().completed>=5&&tasks.stats().transfers>0,'activity completion '+n+' '+JSON.stringify(tasks.stats())+' '+[...visited]);
 const stock=tasks.economy.snapshot();assert(Object.values(stock.stock).every(q=>q>0),"all six jobs produce in crowd "+n);assert(stock.used>0&&stock.completed>=tasks.stats().completed);
 assert.equal(stock.used,Object.values(stock.stock).reduce((n,x)=>n+x,0));
 console.log(n+' actor activity routines passed',tasks.stats(),stock,[...visited]);
}
const pair=locomotion.initialize(act.rest.slice(0,2).map((r,i)=>({key:i?'elder-woman':'elder-man',x:r.x,z:r.z,yaw:r.yaw,phase:0})),models);
const chat=behavior.create(pair,act);let conversed=false;
for(let frame=0;frame<100;frame++){chat.update(.05);locomotion.advance(pair,.05,block,false,chat.goal);if(chat.stats().chatting===2)conversed=true;}
assert(conversed,'paired resting villagers exchange nonverbal gestures');
const loadFile=p=>{const b=fs.readFileSync(p);return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)};
const propExpected=Object.fromEntries(Object.entries(scene.props).map(([key,info])=>{
 const g=skin.glb(loadFile(path.resolve(dir,info.url))),parts=g.j.meshes[0].primitives;
 assert.equal(parts.reduce((n,p)=>n+g.accessor(p.indices).length/3,0),info.triangles,'manifest geometry '+key);
 assert.equal(info.atlases.length,g.j.images.length);
 return [key,parts.map(p=>g.accessor(p.indices).length)];
}));
assert(propExpected['cut-log'].length===2&&propExpected.hammer.length===2&&propExpected['flax-bundle'].length===3,'multi-material regression fixtures');
const totalPropParts=Object.values(propExpected).reduce((sum,p)=>sum+p.length,0);
const EPS=1e-5,approximately=(a,b,e=EPS)=>a.length===b.length&&Array.from(a).every((v,i)=>Math.abs(v-b[i])<e);
for(const [key,a] of Object.entries(models)){
 let lastRig;
 for(let lod=0;lod<2;lod++){
  const g=skin.glb(loadFile(path.resolve(dir,a.lods[lod].url))),rig=skin.rigOf(g),p=g.j.meshes[0].primitives[0],attr=p.attributes;assert.equal(g.accessor(p.indices).length/3,a.lods[lod].triangles);
  const rest=skin.pose(rig,null,0);
  const flex=grip.morph(g.accessor(attr.POSITION),g.accessor(attr.NORMAL),g.accessor(attr.TEXCOORD_0),a.anchors);
  for(const side of [-1,1])assert(flex.sideMask.filter(v=>v===side).length>12,'digit morph both hands '+key+' '+lod);
  assert(flex.delta.every(Number.isFinite)&&flex.normalDelta.every(Number.isFinite));
  assert(Math.max(...flex.delta.map(Math.abs))>.025,'substantial finger curl');
  for(let j=0;j<flex.sideMask.length;j++)if(!flex.sideMask[j])assert.equal(flex.delta[j*3]+flex.delta[j*3+1]+flex.delta[j*3+2],0);

  // Contact starts at the exact physical prop transform, never a snap to the palm.
  for(const sid of act.roles[key]||[]){
   const st=act.stations.find(s=>s.id===sid),item={kind:st.itemKind,key:st.item,source:st.source,delivery:st.delivery,held:true},info=scene.props[item.key],surface=st.source;
   const actor={x:surface.goalX,z:surface.goalZ,yaw:surface.goalYaw,activity:{action:'pickup',contactTime:contact.timing.contact,weight:1,clock:0}};
   const initial=skin.pose(rig,'idle',0,null,behavior.overlay(actor.activity,0)),contactPose={...initial,matrices:new Float32Array(initial.matrices)};
   const m=contact.contact(skin,items,contactPose,rig,a.anchors,item,info,actor,()=>0),table=contact.surfaceMatrix(skin,surface,actor,()=>0);
   assert(approximately(m,table,1e-5),'pickup starts on table '+key+sid);
   const bb=info.bounds,mid=(bb.min[0]+bb.max[0])*.5,depth=(bb.min[2]+bb.max[2])*.5,spread=Math.min((bb.max[0]-bb.min[0])*.38,Math.max(Math.abs(a.anchors['palm.R'][0]),.16)*.8);
   for(const side of item.kind==='tool'||info.carry==='one-hand'?['R']:['L','R']){
    const j=rig.joints.indexOf(rig.byName['hand.'+side]),palm=items.point(contactPose.matrices.subarray(j*16,j*16+16),grip.anchor(a.anchors,side,info,item.kind==='tool'));
    const target=items.point(m,contact.gripTarget(info,a.anchors,side,item.kind==='tool'));
    assert(Math.hypot(...palm.map((v,k)=>v-target[k]))<.055,'hand reaches authored item '+key+sid);
   }
   for(const name of ['pelvis','thigh.L','shin.L','foot.L','thigh.R','shin.R','foot.R']){const j=rig.joints.indexOf(rig.byName[name]);assert(approximately(initial.matrices.subarray(j*16,j*16+16),contactPose.matrices.subarray(j*16,j*16+16)));}
   for(const phase of [contact.timing.contact+.001,contact.timing.pickupEnd]){actor.activity.contactTime=phase;const pose=skin.pose(rig,'idle',0,null,behavior.overlay(actor.activity,0)),result=contact.contact(skin,items,pose,rig,a.anchors,item,info,actor,()=>0);assert(result.every(Number.isFinite));if(phase<1)assert(approximately(result,table,.001),'no pickup snap');}
   const dest=item.kind==='tool'?item.source:item.delivery;Object.assign(actor,{x:dest.goalX,z:dest.goalZ,yaw:dest.goalYaw,activity:{action:'place',contactTime:contact.timing.release,weight:1,clock:0}});
   const place=contact.contact(skin,items,skin.pose(rig,'idle',0,null,behavior.overlay(actor.activity,0)),rig,a.anchors,item,info,actor,()=>0);
   assert(approximately(place,contact.surfaceMatrix(skin,dest,actor,()=>0),1e-5),'placement reaches surface without snapping');
  }
  const hammer=[...ledger.items.values()].find(i=>i.kind==='tool'), pose=skin.pose(rig,'walk',.3);
  const held=items.heldMatrix(skin,pose,rig,a.anchors,hammer,scene.props[hammer.key]);
  const jh=rig.joints.indexOf(rig.byName['hand.R']),palm=items.point(pose.matrices.subarray(jh*16,jh*16+16),grip.anchor(a.anchors,'R',scene.props[hammer.key],true));
  assert(approximately(items.point(held,scene.props[hammer.key].grip.position),palm),'hammer remains in right palm');
  assert(items.heldMatrix(skin,pose,rig,a.anchors,sample,scene.props[sample.key]).every(Number.isFinite));
  const berries=scene.props.berries,bb=berries.bounds,heldBerries=items.heldMatrix(skin,pose,rig,a.anchors,{kind:'resource'},berries);
  assert(approximately(items.point(heldBerries,[(bb.min[0]+bb.max[0])/2,bb.min[1],(bb.min[2]+bb.max[2])/2]),(()=>{const p=items.point(pose.matrices.subarray(jh*16,jh*16+16),grip.anchor(a.anchors,'R',berries));return [p[0],p[1]+.028,p[2]+.015]})()),'small bundle rests in right palm');
  // Render-phase regression: carry used to throw only for this one-handed
  // resource (the pickup and placement lerps already returned typed matrices).
  for(const phase of [0,.05,.5,1.2,2.8])for(const action of ['pickup','carry','place']){
   const st=act.stations.find(s=>s.item==='berries'),surface=action==='place'?st.delivery:st.source,actor={x:surface.goalX,z:surface.goalZ,yaw:surface.goalYaw,activity:{action,contactTime:phase,weight:1,clock:phase}},contactPose=skin.pose(rig,'walk',phase,null,behavior.overlay(actor.activity,phase));
   const matrix=contact.contact(skin,items,contactPose,rig,a.anchors,{kind:'resource',held:true,source:st.source,delivery:st.delivery},berries,actor,()=>0);
   assert(matrix instanceof Float32Array&&matrix.every(Number.isFinite)&&contactPose.matrices.every(Number.isFinite),'berry '+key+' '+action+' '+phase);
  }
  if(a.gender==='female'){
   const positions=g.accessor(attr.POSITION),uv=g.accessor(attr.TEXCOORD_0),originalJ=g.accessor(attr.JOINTS_0),originalW=g.accessor(attr.WEIGHTS_0),indices=g.accessor(p.indices),fix=grip.repairSleeves(positions,uv,indices,originalJ,originalW,rig,a.height);
   assert.equal(fix.sleeves,2,'both sleeves isolated '+key+' '+lod);assert(fix.repaired>=65);
   const arm=new Set(['forearm.L','forearm.R','upperArm.L','upperArm.R'].map(n=>rig.joints.indexOf(rig.byName[n])));let changed=0;
   for(let i=0;i<positions.length/3;i++){const o=i*4;if(approximately(fix.weights.subarray(o,o+4),originalW.subarray(o,o+4))&&approximately(fix.joints.subarray(o,o+4),originalJ.subarray(o,o+4)))continue;changed++;assert(uv[i*2]>.5&&uv[i*2]<.75&&uv[i*2+1]>.25&&uv[i*2+1]<.5);assert(Math.abs(fix.weights.subarray(o,o+4).reduce((a,b)=>a+b,0)-1)<EPS);for(let k=0;k<4;k++)if(fix.weights[o+k]>0)assert(arm.has(fix.joints[o+k]));}
   assert(changed>30,'wrist skin weights corrected');
  }
  for(let j=0;j<17;j++)assert(approximately(rest.matrices.subarray(j*16,j*16+16),[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]),'bind identity '+key);
  const expressive=skin.pose(rig,'walk',.35,null,e0),plain=skin.pose(rig,'walk',.35);
  for(const name of ['pelvis','thigh.L','shin.L','foot.L','thigh.R','shin.R','foot.R']){
   const ji=rig.joints.indexOf(rig.byName[name]);assert(ji>=0);
   assert(approximately(expressive.matrices.subarray(ji*16,ji*16+16),plain.matrices.subarray(ji*16,ji*16+16)),'expression must not disturb leg IK');
  }
  const spine=rig.joints.indexOf(rig.byName.spine);assert(expressive.matrices[spine*16+6]>plain.matrices[spine*16+6]+.025,'forward pitch');
  for(const name of ['hand.L','hand.R']){const ji=rig.joints.indexOf(rig.byName[name]);assert(!approximately(expressive.matrices.subarray(ji*16,ji*16+16),plain.matrices.subarray(ji*16,ji*16+16)));}
  const a0=skin.pose(rig,'walk',0),a1=skin.pose(rig,'walk',rig.clips.walk.duration*.29),end=skin.pose(rig,'walk',rig.clips.walk.duration);
  assert(approximately(a0.matrices,end.matrices),'loop seam');
  const mixed=skin.pose(rig,'walk',.3,{clip:'idle',time:.41,weight:1});assert(approximately(mixed.matrices,skin.pose(rig,'idle',.41).matrices));assert(!approximately(a0.matrices,a1.matrices),'walk moves');
  const p0=g.accessor(attr.POSITION),j=g.accessor(attr.JOINTS_0),w=g.accessor(attr.WEIGHTS_0),delta=p.targets?g.accessor(p.targets[0].POSITION):null;
  assert.equal(a0.morph,p.targets?1:0);assert.equal(skin.pose(rig,'idle',0).morph,0);
  // Verify a distributed sample returns original position at rest, and
  // animated weighted positions are finite and move inside a sane envelope.
  let moved=0;for(let k=0;k<p0.length/3;k+=19){const pos=Array.from(p0.subarray(k*3,k*3+3)),joints=j.subarray(k*4,k*4+4),weights=w.subarray(k*4,k*4+4),d=delta?Array.from(delta.subarray(k*3,k*3+3)):[0,0,0];
   assert(approximately(pos,skin.skinPoint(pos,joints,weights,rest.matrices),2e-5));const q=skin.skinPoint(pos,joints,weights,a1.matrices,d,a1.morph);assert(q.every(Number.isFinite)&&Math.hypot(...q)<4);if(!approximately(pos,q,1e-3))moved++;
  }assert(moved>20);
  if(lastRig){assert.deepEqual(rig.nodes,lastRig.nodes);assert(approximately(skin.pose(lastRig,'walk',.31).matrices,skin.pose(rig,'walk',.31).matrices));assert(approximately(skin.pose(lastRig,'walk',.31,null,e0).matrices,skin.pose(rig,'walk',.31,null,e0).matrices));}lastRig=rig;
 }
 console.log('GLB and skin evaluation passed',key);
}
const source=html.split('<script>').at(-1).split('</script>')[0],calls={draw:0,instanced:0,download:0,skinMatrices:0,integerAttributes:0};let attrs=0,raf;
const gl=new Proxy({}, {get(_,k){if(k==='getShaderParameter'||k==='getProgramParameter')return ()=>true;if(k==='getAttribLocation')return ()=>attrs++;if(k==='uniformMatrix4fv')return (_,trans,data)=>{assert(data?.every(Number.isFinite),'nonfinite render transform');if(data?.length===272)calls.skinMatrices++};if(k==='vertexAttribIPointer')return ()=>calls.integerAttributes++;if(k==='drawElements')return ()=>calls.draw++;if(k==='drawElementsInstanced')return ()=>calls.instanced++;if(k==='createShader'||k==='createProgram'||k==='createVertexArray'||k==='createBuffer'||k==='createTexture'||k==='getUniformLocation')return ()=>({});if(typeof k==='string'&&k.match(/^[A-Z_0-9]+$/))return 1;return ()=>{}}});
const nodes={};function node(id){if(!nodes[id])nodes[id]={id,style:{},hidden:false,clientWidth:400,clientHeight:780,textContent:'',classList:{toggle:()=>{}},innerHTML:'',getContext:()=>gl,addEventListener:(k,f)=>{nodes[id]['on'+k]=f},append:()=>{},setPointerCapture:()=>{},getBoundingClientRect:()=>({left:0,top:0,width:125,height:125})};return nodes[id]}
for(const [k,v] of Object.entries(data))node(k).textContent=v;
const context={document:{getElementById:node,querySelector:node,createElement:node},window:{addEventListener:()=>{}},console,performance:{now:()=>1000},devicePixelRatio:1,requestAnimationFrame:f=>{raf=f},fetch:async u=>{calls.download++;return {ok:true,arrayBuffer:async()=>loadFile(path.resolve(dir,u))}},Blob,createImageBitmap:async()=>({width:256,height:256,close(){}}),TextDecoder,URL,setTimeout};
vm.createContext(context);
for(const n of ['npc_skinning.js','npc_locomotion.js','npc_expression.js','npc_grip.js','npc_items.js','npc_economy.js','npc_contact.js','npc_behavior.js','npc_motion_pass.js'])vm.runInContext(fs.readFileSync(path.join(dir,n),'utf8'),context);
vm.runInContext(source,context);
(async()=>{
 for(let i=0;i<200&&!raf;i++)await new Promise(r=>setTimeout(r,10));assert(raf,'benchmark did not start');
 raf(1400);assert(calls.skinMatrices>0&&calls.integerAttributes===Object.keys(models).length*2+totalPropParts&&calls.instanced>0);assert(node('hud').innerHTML.includes('villagers submitted'));
 const actual=JSON.parse(vm.runInContext('JSON.stringify(Object.fromEntries([...npc.propModels].map(([k,m])=>[k,m.parts.map(p=>p.count)])))',context));
 assert.deepEqual(actual,propExpected,'every equipment primitive uploaded');
 assert.equal(vm.runInContext('npc.models.size',context),22);assert.equal(vm.runInContext('npcActors.length',context),11);
 assert.equal(vm.runInContext('npcClip',context),'routine');assert(node('hud').innerHTML.includes('working'));
 for(let k=0;k<30;k++)raf(1410+k*12);
 assert(vm.runInContext('routines.reserved.size>0',context));
 const live=vm.runInContext("(()=>{const visited=new Set();for(let i=0;i<4800;i++){routines.update(.05);NpcLocomotion.advance(npcActors,.05,(x,z)=>blocked(x,z,surfaceHeight(x,z)),false,routines.goal);for(const a of npcActors)if(a.activity.state==='working')visited.add(a.activity.slot);}return {completed:routines.stats().completed,transfers:routines.stats().transfers,visited:visited.size}})()",context);
 assert(live.completed>=5&&live.transfers>0&&live.visited>=4,'built scene routine completion '+JSON.stringify(live));console.log('Built scene daily activities passed',live);
 // Force a herbalist through live pickup, carry and delivery while rendering
 // each frame, independently of camera position and normal yard schedules.
 const berryLive=vm.runInContext(`(()=>{const a=npc.layout(1,'herbalist')[0],st=SCENE.activities.stations.find(s=>s.item==='berries');Object.assign(a,{x:st.source.goalX,z:st.source.goalZ,yaw:st.source.goalYaw});NpcLocomotion.initialize([a],SCENE.npc);const jobs=NpcBehavior.create([a],SCENE.activities);const seen=new Set();const vp=new Float32Array(16);for(let i=0;i<2200;i++){jobs.update(.05);NpcLocomotion.advance([a],.05,(x,z)=>blocked(x,z,surfaceHeight(x,z)),false,jobs.goal);if(a.activity.slot===st.id)seen.add(a.activity.action);npc.draw({actors:[a],eye:[a.x,1.6,a.z],vp,time:i*.05,clip:'wander',lodMode:i%2?'near':'far',ground:surfaceHeight,yaw:0,previousProgram:null,natural:true,activities:true,itemLedger:jobs.items});if(jobs.items.get(st.id).transfers>0)return {actions:[...seen],transfers:jobs.items.get(st.id).transfers};}return {actions:[...seen],transfers:0};})()`,context);
 assert(berryLive.transfers>0&&['pickup','carry','place'].every(a=>berryLive.actions.includes(a)),'rendered berry cycle '+JSON.stringify(berryLive));console.log('Rendered berry lifecycle passed',berryLive);
 const storage=vm.runInContext('routines.economy.snapshot().used',context);assert(storage>0);
 node('npc-clip').onchange({target:{value:'wander'}});
 assert.equal(vm.runInContext('routines.economy.snapshot().used',context),storage,'mode switch preserves delivered resources');
 assert.equal(vm.runInContext('routines.economy.snapshot().promised',context),0,'mode switch refunds unfinished work');
 assert(node('stock-summary').textContent.includes(String(storage)));
 node('stock-reset').onclick();assert.equal(vm.runInContext('routines.economy.snapshot().used',context),0);assert.equal(vm.runInContext('routines.economy.remaining("metal")',context),act.stations.find(s=>s.id==='metal').production.supply);
 assert(vm.runInContext('npcNatural&&npcActors.every(a=>a.expression)',context));
 node('npc-natural').onchange({target:{checked:false}});assert.equal(vm.runInContext('npcNatural',context),false);
 node('npc-natural').onchange({target:{checked:true}});assert.equal(vm.runInContext('npcNatural',context),true);
 assert(vm.runInContext("new Set(npcActors.map(a=>a.hair)).size>=7",context));
 assert(vm.runInContext("npcActors.every(a=>npc.hairPalette[a.hair])",context));
 node('npc-hair').onchange({target:{value:'auburn'}});assert.equal(vm.runInContext('npcHair',context),'auburn');
 node('npc-hair').onchange({target:{value:'auto'}});
 node('npc-count').onchange({target:{value:'44'}});raf(1800);
 const starts=vm.runInContext('npcActors.map(a=>[a.x,a.z])',context);for(let k=0;k<90;k++)raf(1810+k*25);
 assert(vm.runInContext('npcActors.some(a=>a.blend>0)',context));
 assert(vm.runInContext('npcActors.some(a=>a.walkTime>a.phase*SCENE.npc[a.key].walkDuration)',context));assert.equal(vm.runInContext('npcActors.length',context),44);assert(vm.runInContext("new Set(npcActors.filter(a=>a.key==='woodcutter').map(a=>a.hair)).size>=3",context));assert(node('hud').innerHTML.includes('/ 44 villagers'));
 node('npc-lod').onchange({target:{value:'far'}});raf(4500);assert(node('hud').innerHTML.includes('0 near'));
 node('npc-lod').onchange({target:{value:'near'}});raf(4900);assert(node('hud').innerHTML.includes('· 0 far'));
 node('npc-pause').onclick({currentTarget:node('npc-pause')});let before=vm.runInContext('npcClock',context);raf(5300);assert.equal(vm.runInContext('npcClock',context),before);
 node('npc-pause').onclick({currentTarget:node('npc-pause')});raf(5700);assert(vm.runInContext('npcClock',context)>before);
 node('npc-focus').onchange({target:{value:'village-child'}});raf(6100);assert.equal(vm.runInContext('npcActors.length',context),1);assert.equal(vm.runInContext('npcActors[0].key',context),'village-child');assert(node('npc-count').disabled);
 node('npc-clip').onchange({target:{value:'idle'}});raf(6500);assert.equal(vm.runInContext('npcClip',context),'idle');
 node('npc-clip').onchange({target:{value:'turn'}});const point=vm.runInContext('JSON.stringify([npcActors[0].x,npcActors[0].z])',context);
 for(let k=0;k<80;k++)raf(6510+k*25);
 assert.equal(vm.runInContext('JSON.stringify([npcActors[0].x,npcActors[0].z])',context),point);
 assert(vm.runInContext('npcActors[0].drillIndex>=1&&npcActors[0].walkTime>0',context));
 node('npc-clip').onchange({target:{value:'idle'}});
 node('reset').onclick();raf(8800);assert.equal(vm.runInContext('npcActors.length',context),44);assert(vm.runInContext("new Set(npcActors.filter(a=>a.key==='woodcutter').map(a=>a.hair)).size>=3",context));assert.equal(vm.runInContext('px',context),0);
 assert(vm.runInContext('npcActors.every(a=>Math.abs(surfaceHeight(a.x,a.z))<.001)',context));
 console.log('Mocked browser control/draw flow passed',calls,node('hud').innerHTML);
})().catch(e=>{console.error(e);process.exit(1)});
