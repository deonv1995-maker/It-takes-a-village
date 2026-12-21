// Role goals, exclusive reservations and finite object transfers. Movement is
// delegated to NpcLocomotion; production inventory is delegated to NpcEconomy.
(function(root){
'use strict';
const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
const Contact=typeof NpcContact!=='undefined'?NpcContact:require('./npc_contact.js'),T=Contact.timing;
function create(actors,config,existingEconomy=null){
 const Items=typeof NpcItems!=='undefined'?NpcItems:require('./npc_items.js'),items=Items.create(config);
 const Economy=typeof NpcEconomy!=='undefined'?NpcEconomy:require('./npc_economy.js'),economy=existingEconomy||Economy.create(config);
 for(const item of items.items.values())if(item.kind==='resource')item.enabled=economy.remaining(item.id)>0;
 const slots=new Map([...config.stations,...config.rest].map(s=>[s.id,s])),reserved=new Map();
 const states=new Map(actors.map((a,i)=>{
  const t={id:i,roles:config.roles[a.key]||[],state:'waiting',delay:.2+(i%7)*.22,elapsed:0,slot:null,goal:null,retry:0,action:null,contactTime:0,weight:0,clock:0,social:false,completed:0,rested:0};
  a.activity=t;return [a,t];
 }));
 function release(t){if(t.slot&&reserved.get(t.slot)===t.id){economy.cancel(t.slot,t.id);items.release(t.slot,t.id);reserved.delete(t.slot);}t.slot=null;t.goal=null;t.returning=false;}
 function setGoal(t,s,type){t.goal={x:s.goalX??s.x,z:s.goalZ??s.z,yaw:s.goalYaw??s.yaw};t.state=type;t.elapsed=0;t.retry=0;}
 function claim(t,ids,type){for(const id of ids){if(reserved.has(id))continue;const s=slots.get(id);if(!s)continue;const item=items.get(id);
 if(s.production&&!economy.reserve(id,t.id))continue;
 if(item&&!items.reserve(id,t.id)){economy.cancel(id,t.id);continue;}reserved.set(id,t.id);t.slot=id;t.oneHand=!!item&&(item.kind==='tool'||s.carry==='one-hand');setGoal(t,item?items.surface(item):s,type);return true;}return false;}
 function beginRest(t){const ids=config.rest.map(s=>s.id);const off=t.id%ids.length;return claim(t,ids.slice(off).concat(ids.slice(0,off)),'to-rest');}
 function finish(t,worked){if(worked){t.completed++;const item=items.get(t.slot);if(item&&item.kind==='resource'){item.displayStock=true;item.place='source';item.enabled=economy.remaining(t.slot)>0;}}
 else t.rested++;release(t);t.state='waiting';t.elapsed=0;t.delay=.5+(t.id%4)*.2;if(worked)beginRest(t);}
 function update(dt){
  dt=clamp(dt,0,.055);
  for(const [a,t] of states){
   t.elapsed+=dt;const item=items.get(t.slot);
   if(t.state==='waiting'){
    t.delay-=dt;if(t.delay<=0){const off=t.roles.length?t.completed%t.roles.length:0,ids=t.roles.slice(off).concat(t.roles.slice(0,off));if(!claim(t,ids,'to-work')&&!beginRest(t))t.delay=.8+(t.id%5)*.19;}
   }else if(t.state==='to-work'||t.state==='to-rest'||t.state==='to-delivery'||t.state==='to-return'){
    if(a.arrived){
     if(t.state==='to-delivery'||t.state==='to-return'){t.returning=t.state==='to-return';t.state='placing';t.action='place';t.contactTime=0;}
     else if(t.state==='to-rest'){t.state='resting';t.action='rest';}
     else {t.state='working';t.action=item?'pickup':slots.get(t.slot).action;}
     t.elapsed=0;t.clock=0;t.contactTime=0;
    }else if(t.elapsed>50||a.goalBlocked&&++t.retry>(item?.held?12:4)){
     // Don't teleport a carried batch back to the table on a blocked route.
     // Return physically; if the source is occupied too, queue there.
     if(item?.held){if(t.state!=='to-return'){setGoal(t,item.source,'to-return');t.action='carry';}else{t.elapsed=0;t.retry=0;}}
     else{release(t);t.state='waiting';t.delay=1.0+(t.id%4)*.3;}
    }
   }else if(t.state==='working'){
    t.clock+=dt;
    if(item){
     if(t.elapsed<T.pickupEnd){t.action='pickup';t.contactTime=t.elapsed;if(!item.held&&t.elapsed>=T.contact)items.pickup(item.id,t.id);}
     else if(item.kind==='resource'&&item.held){setGoal(t,items.destination(item),'to-delivery');t.action='carry';}
     else if(item.kind==='tool'){
      if(t.elapsed<T.hammerEnd){t.action='hammer';t.contactTime=t.elapsed-T.pickupEnd;}
      else{t.action='place';t.contactTime=t.elapsed-T.hammerEnd;
       if(t.contactTime>=T.release&&item.held){items.put(item.id,t.id,false);if(!economy.commit(t.slot,t.id))throw Error('Missing production reservation');}
       if(t.contactTime>=T.placeEnd)finish(t,true);
      }
     }
    }else if(t.elapsed>=4.8){if(!economy.commit(t.slot,t.id))throw Error('Missing production reservation');finish(t,true);}
   }else if(t.state==='placing'){
    t.clock+=dt;t.contactTime=t.elapsed;
    if(t.elapsed>=T.release&&item?.held){if(!t.returning&&!economy.commit(t.slot,t.id))throw Error('Missing delivery reservation');items.put(item.id,t.id,!t.returning);}
    if(t.elapsed>=T.placeEnd){if(t.returning){release(t);t.state='waiting';t.delay=1.5;}else finish(t,true);}
   }else if(t.state==='resting'){
    t.clock+=dt;if(t.elapsed>=3.2+(t.id%5)*.5)finish(t,false);
   }
   const active=t.state==='working'||t.state==='resting'||t.state==='placing'||t.state==='to-delivery'||t.state==='to-return';
   if(t.state==='to-delivery'||t.state==='to-return')t.clock+=dt;
   t.weight+=clamp((active?1:0)-t.weight,-dt*3.2,dt*3.2);
   if(!active&&t.weight<.001)t.action=null;
  }
  const groups=new Map();for(const t of states.values()){t.social=false;if(t.state==='resting'){const pair=slots.get(t.slot)?.pair;if(pair){if(!groups.has(pair))groups.set(pair,[]);groups.get(pair).push(t);}}}
  for(const group of groups.values())if(group.length>=2)for(const t of group)t.social=true;
 }
 function goal(a){return states.get(a)?.goal??null;}
 function stats(){const counts={working:0,resting:0,traveling:0,waiting:0,chatting:0,completed:0,carrying:0,transfers:0};
  for(const t of states.values()){if(t.state.startsWith('to-'))counts.traveling++;else if(t.state==='placing')counts.working++;else counts[t.state]++;counts.completed+=t.completed;if(t.social)counts.chatting++;}
  for(const i of items.items.values()){if(i.held)counts.carrying++;counts.transfers+=i.transfers;}return counts;}
 function dispose(){for(const t of states.values())release(t);}
 return {update,goal,stats,states,reserved,items,economy,dispose};
}
function overlay(t,time){
 if(!t||!t.action||t.weight<.001)return null;
 const w=t.weight,p=t.clock*2*Math.PI/2.2,out={},put=(k,x,y,z)=>out[k]=[x*w,y*w,z*w];
 if(t.action==='rest'){
  const talk=t.social?1:0;put('head',(1.1+talk*3)*Math.sin(time*1.4),8*Math.sin(time*.82+t.id),1.3*Math.sin(time*.7));
  put('forearm.L',-(8+talk*13)*Math.max(0,Math.sin(p+t.id)),0,0);put('hand.R',2*Math.sin(p*.7),4*Math.sin(p),0);
 }else if(['carry','pickup','place'].includes(t.action)){
  const phase=t.contactTime||0,reach=t.action==='pickup'?1-Contact.smooth((phase-T.contact)/(T.pickupEnd-T.contact)):t.action==='place'?Contact.smooth(phase/T.release)*(1-Contact.smooth((phase-T.release)/(T.placeEnd-T.release))):0;
  put('spine',3+33*reach,0,0);put('head',8*reach,0,0);for(const side of ['L','R']){if(t.oneHand&&side==='L'){put('upperArm.L',-3,0,-2);put('forearm.L',-8,0,0);continue;}const sign=side==='L'?1:-1;put('upperArm.'+side,-13,0,-sign*4);put('forearm.'+side,-56,sign*3,0);put('hand.'+side,-7,0,0);}
 }else if(t.action==='hammer'){
  const ramp=Contact.smooth(t.contactTime/.38)*Contact.smooth((T.hammerEnd-T.pickupEnd-t.contactTime)/.38),swing=.5+.5*Math.sin(t.clock*2*Math.PI/1.05);
  const blend=(a,b)=>a+(b-a)*ramp;
  put('spine',blend(3,4+4*swing),ramp,0);put('head',7*ramp,0,0);
  put('upperArm.R',blend(-13,-18-38*swing),0,blend(4,5));put('forearm.R',blend(-56,-18-38*swing),blend(-3,-5),0);put('hand.R',blend(-7,-8+13*swing),-4*ramp,0);
  put('upperArm.L',-3*(1-ramp),0,-2*(1-ramp));put('forearm.L',blend(-8,-25),0,0);put('hand.L',0,0,0);
 }else{
  const reach=t.action==='pickup'||t.action==='place'?25:18;
  put('spine',9+2*Math.sin(p),0,0);put('head',9,0,0);
  for(const side of ['L','R']){const s=side==='L'?1:-1;put('upperArm.'+side,-reach,0,s*2);put('forearm.'+side,-32,s*3,0);put('hand.'+side,-8,s*3,0);}
 }
 return out;
}
function merge(a,b){if(!b)return a;if(!a)return b;const r={...a};for(const [name,v] of Object.entries(b)){const old=r[name]||[0,0,0];r[name]=v.map((x,i)=>x+old[i]);}return r;}
const api={create,overlay,merge};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcBehavior=api;
})(typeof globalThis!=='undefined'?globalThis:this);
