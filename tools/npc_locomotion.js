// Deterministic NPC-yard steering, independent of renderer and player controls.
// This is a review controller, not persistent village AI or pathfinding.
(function(root){
'use strict';
const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
const TAU=Math.PI*2,wrap=a=>((a+Math.PI)%TAU+TAU)%TAU-Math.PI;
function next(a){a.rng=(Math.imul(a.rng,1664525)+1013904223)>>>0;return a.rng/4294967296;}
function selectTarget(a,blocked){
 for(let i=0;i<12;i++){
  const x=-9+18*next(a),z=-13+24*next(a);
  if(Math.hypot(x-a.x,z-a.z)>2&&!blocked(x,z)){a.tx=x;a.tz=z;return;}
 }
 a.tx=a.x;a.tz=a.z;
}
function initialize(actors,assets){
 actors.forEach((a,i)=>{
  a.rng=(0xd5c53d1+Math.imul(i+1,0x9e3779b1))>>>0;
  a.walkSpeed=assets[a.key].walkSpeed;a.preferredSpeed=a.walkSpeed*(.90+.20*next(a));a.idleDelay=.1+next(a)*2.5;
  a.walkTime=a.phase*assets[a.key].walkDuration;a.idleTime=a.phase*2.4;
  a.blend=0;a.speed=0;a.stuck=0;a.tx=a.x;a.tz=a.z;a.radius=.30;
 });
 return actors;
}
function advance(actors,dt,blocked){
 dt=clamp(dt,0,.055);
 for(const a of actors){
  a.idleTime+=dt;let traveled=0;
  if(a.idleDelay>0){
   a.idleDelay=Math.max(0,a.idleDelay-dt);
   a.speed=0;
   if(a.idleDelay===0)selectTarget(a,blocked);
  }else{
   const dx=a.tx-a.x,dz=a.tz-a.z,d=Math.hypot(dx,dz);
   if(d<.12){a.idleDelay=.65+next(a)*2.4;a.speed=0;}
   else {
    const targetYaw=Math.atan2(dx,dz),err=wrap(targetYaw-a.yaw);
    a.yaw=wrap(a.yaw+clamp(err,-2.6*dt,2.6*dt));
    if(Math.abs(err)>.75)a.speed=Math.max(0,a.speed-3*dt);
    else a.speed=Math.min(a.preferredSpeed,a.speed+2*dt,Math.sqrt(2*1.6*Math.max(0,d-.07)),d/Math.max(dt,.001));
    const step=a.speed*dt;
    if(step>0){
     const directions=[0,.65,-.65,1.15,-1.15];
     let moved=false;
     for(const offset of directions){
      const yaw=a.yaw+offset,x=a.x+Math.sin(yaw)*step,z=a.z+Math.cos(yaw)*step;
      if(Math.abs(x)>10||z< -14||z>12||blocked(x,z))continue;
      // Use existing actor state; movement may not step inside another body.
      if(actors.some(b=>b!==a&&Math.hypot(x-b.x,z-b.z)<a.radius+b.radius))continue;
      a.x=x;a.z=z;traveled=step;moved=true;break;
     }
     if(!moved){a.speed=0;a.stuck+=dt;}else a.stuck=0;
    }
    if(a.stuck>.45){a.stuck=0;selectTarget(a,blocked);}
   }
  }
  // Advance the gait by actual travel, not elapsed time, to keep foot speed
  // tied to the source stride. Idle weight approaches its target smoothly.
  a.walkTime+=traveled/Math.max(a.walkSpeed,.01);
  const moving=traveled>1e-5?1:0;
  a.blend+=clamp(moving-a.blend,-dt*5,dt*5);
 }
}
const api={initialize,advance};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcLocomotion=api;
})(typeof globalThis!=='undefined'?globalThis:this);
