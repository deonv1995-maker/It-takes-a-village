// Yard activity controller. Owns reservations, goals and task timing; actual
// movement stays in NpcLocomotion. No inventory or production state is mocked.
(function(root){
'use strict';
const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
function create(actors,config){
 const slots=new Map([...config.stations,...config.rest].map(s=>[s.id,s]));
 const reserved=new Map();
 const states=new Map(actors.map((a,i)=>{
  const t={id:i,roles:config.roles[a.key]||[],state:'waiting',delay:.2+(i%7)*.22,elapsed:0,slot:null,goal:null,retry:0,action:null,weight:0,clock:0,social:false,completed:0,rested:0};
  a.activity=t;return [a,t];
 }));
 function release(t){if(t.slot&&reserved.get(t.slot)===t.id)reserved.delete(t.slot);t.slot=null;t.goal=null;}
 function claim(t,ids,type){for(const id of ids){if(reserved.has(id))continue;const s=slots.get(id);if(!s)continue;reserved.set(id,t.id);t.slot=id;t.goal={x:s.goalX??s.x,z:s.goalZ??s.z,yaw:s.goalYaw??s.yaw};t.state=type;t.elapsed=0;t.retry=0;return true;}return false;}
 function beginRest(t){const ids=config.rest.map(s=>s.id);const off=t.id%ids.length;return claim(t,ids.slice(off).concat(ids.slice(0,off)),'to-rest');}
 function update(dt){
  dt=clamp(dt,0,.055);
  for(const [a,t] of states){
   t.elapsed+=dt;
   if(t.state==='waiting'){
    t.delay-=dt;
    if(t.delay<=0){
     const off=t.roles.length?t.completed%t.roles.length:0,ids=t.roles.slice(off).concat(t.roles.slice(0,off));
     if(!claim(t,ids,'to-work')&&!beginRest(t))t.delay=.8+(t.id%5)*.19;
    }
   }else if(t.state==='to-work'||t.state==='to-rest'){
    if(a.arrived){
     t.state=t.state==='to-work'?'working':'resting';t.elapsed=0;t.clock=0;
     t.action=t.state==='working'?slots.get(t.slot).action:'rest';
     // Hold the station goal while occupied; the movement controller faces it.
    }else if(t.elapsed>42||a.goalBlocked&&++t.retry>8){release(t);t.state='waiting';t.delay=1.0+(t.id%4)*.3;}
   }else if(t.state==='working'||t.state==='resting'){
    t.clock+=dt;const duration=t.state==='working'?4.8+(t.id%4)*.65:3.2+(t.id%5)*.5;
    if(t.elapsed>=duration){
     const worked=t.state==='working';if(worked)t.completed++;else t.rested++;
     release(t);t.state='waiting';t.elapsed=0;t.delay=.5+(t.id%4)*.2;
     if(worked)beginRest(t);
    }
   }
   const active=t.state==='working'||t.state==='resting';
   t.weight+=clamp((active?1:0)-t.weight,-dt*3.2,dt*3.2);
   if(!active&&t.weight<.001)t.action=null;
  }
  // A paired rest area provides a nonverbal conversation only while both
  // occupants are actually stationary in their reserved rest slots.
  const groups=new Map();
  for(const t of states.values()){t.social=false;if(t.state==='resting'){const pair=slots.get(t.slot)?.pair;if(pair){if(!groups.has(pair))groups.set(pair,[]);groups.get(pair).push(t);}}}
  for(const group of groups.values())if(group.length>=2)for(const t of group)t.social=true;
 }
 function goal(a){return states.get(a)?.goal??null;}
 function stats(){const counts={working:0,resting:0,traveling:0,waiting:0,chatting:0,completed:0};
  for(const t of states.values()){if(t.state.startsWith('to-'))counts.traveling++;else counts[t.state]++;counts.completed+=t.completed;if(t.social)counts.chatting++;}return counts;}
 return {update,goal,stats,states,reserved};
}
// Additive pose offsets in degrees. Small reaching/inspection movements
// use the existing wrists, elbows, shoulders and spine, never leg or root.
function overlay(t,time){
 if(!t||!t.action||t.weight<.001)return null;
 const w=t.weight,p=t.clock*2*Math.PI/(t.action==='inspect'?2.9:2.2);
 const out={};const put=(k,x,y,z)=>out[k]=[x*w,y*w,z*w];
 if(t.action==='rest'){
  const talk=t.social?1:0;
  put('head',(1.1+talk*3)*Math.sin(time*1.4),8*Math.sin(time*.82+t.id),1.3*Math.sin(time*.7));
  put('forearm.L',-(8+talk*13)*Math.max(0,Math.sin(p+t.id)),0,0);put('hand.R',2*Math.sin(p*.7),4*Math.sin(p),0);
 }else{
  put('spine',5+1.5*Math.sin(p),1.8*Math.sin(p*.5),0);put('head',7+3*Math.cos(p),2*Math.sin(p),0);
  const reach=t.action==='inspect'?12:18;
  for(const side of ['L','R']){
   const s=side==='L'?1:-1,phase=p+(side==='L'?0:1.2);
   put('upperArm.'+side,-reach-3*Math.sin(phase),0,s*3);
   put('forearm.'+side,-31-11*Math.sin(phase),s*3,0);
   put('hand.'+side,-5+7*Math.cos(phase),s*6*Math.sin(phase),0);
  }
 }
 return out;
}
function merge(a,b){if(!b)return a;if(!a)return b;const r={...a};for(const [name,v] of Object.entries(b)){const old=r[name]||[0,0,0];r[name]=v.map((x,i)=>x+old[i]);}return r;}
const api={create,overlay,merge};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcBehavior=api;
})(typeof globalThis!=='undefined'?globalThis:this);
