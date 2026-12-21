// Deterministic NPC-yard steering, independent of renderer and player controls.
// This is a review controller, not persistent village AI or pathfinding.
(function(root){
'use strict';
const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
const TAU=Math.PI*2,wrap=a=>((a+Math.PI)%TAU+TAU)%TAU-Math.PI;
const approach=(now,target,step)=>now+clamp(target-now,-step,step);
function next(a){a.rng=(Math.imul(a.rng,1664525)+1013904223)>>>0;return a.rng/4294967296;}
function selectTarget(a,blocked){
 for(let i=0;i<12;i++){
  const x=-9+18*next(a),z=-13+24*next(a);
  if(Math.hypot(x-a.x,z-a.z)>2&&!blocked(x,z)){a.tx=x;a.tz=z;a.detourTime=0;return;}
 }
 a.tx=a.x;a.tz=a.z;
}
function initialize(actors,assets){
 actors.forEach((a,i)=>{
  a.rng=(0xd5c53d1+Math.imul(i+1,0x9e3779b1))>>>0;
  a.walkSpeed=assets[a.key].walkSpeed;a.walkDuration=assets[a.key].walkDuration;a.preferredSpeed=a.walkSpeed*(.90+.20*next(a));a.idleDelay=.1+next(a)*2.5;
  a.walkTime=a.phase*a.walkDuration;a.idleTime=a.phase*2.4;
  a.blend=0;a.turnBlend=0;a.turnRate=0;a.turnIntent=0;a.speed=0;a.stuck=0;a.tx=a.x;a.tz=a.z;a.radius=.30;
  a.detourTime=0;a.detourYaw=a.yaw;a.avoidSide=next(a)<.5?-1:1;
  a.drillDelay=.35;a.drillYaw=a.yaw;a.drillIndex=0;
 });
 return actors;
}
function freeAt(a,actors,blocked,x,z,margin=0){
 if(Math.abs(x)>10||z< -14||z>12||blocked(x,z))return false;
 for(const b of actors){if(b===a)continue;const r=a.radius+b.radius+margin,dx=x-b.x,dz=z-b.z;if(dx*dx+dz*dz<r*r)return false;}
 return true;
}
function clearHeading(a,actors,blocked,yaw,distance){
 // Check a short midpoint and farther look-ahead so steering is selected
 // before translation. A detour is a new heading, not a sideways displacement.
 return freeAt(a,actors,blocked,a.x+Math.sin(yaw)*distance*.48,a.z+Math.cos(yaw)*distance*.48)
   &&freeAt(a,actors,blocked,a.x+Math.sin(yaw)*distance,a.z+Math.cos(yaw)*distance,.025);
}
function chooseHeading(a,actors,blocked,goalYaw,distance,dt){
 const look=Math.min(distance,Math.max(.48,.48+a.speed*.40));
 a.detourTime=Math.max(0,a.detourTime-dt);
 if(a.detourTime>0&&clearHeading(a,actors,blocked,a.detourYaw,look))return a.detourYaw;
 if(clearHeading(a,actors,blocked,goalYaw,look)){a.detourTime=0;return goalYaw;}
 for(const angle of [.65,1.10,1.55,2.05]){
  for(const side of [a.avoidSide,-a.avoidSide]){
   const yaw=wrap(goalYaw+angle*side);
   if(clearHeading(a,actors,blocked,yaw,look)){
    a.avoidSide=side;a.detourTime=.65;a.detourYaw=yaw;return yaw;
   }
  }
 }
 return null;
}
function steer(a,desired,dt){
 const error=wrap(desired-a.yaw);
 const desiredRate=clamp(error*4.8,-2.5,2.5);
 a.turnRate=approach(a.turnRate,desiredRate,9*dt);
 // Prevent overshoot when the remaining heading error is small.
 let delta=a.turnRate*dt;
 if(Math.sign(delta)===Math.sign(error)&&Math.abs(delta)>Math.abs(error)){delta=error;a.turnRate=0;}
 if(Math.abs(error)<.003&&Math.abs(a.turnRate)<.09){delta=error;a.turnRate=0;}
 a.yaw=wrap(a.yaw+delta);
 a.turnIntent=approach(a.turnIntent,clamp(error/.75,-1,1),dt*4);
 return delta;
}
function advance(actors,dt,blocked,drill=false,goalFor=null){
 dt=clamp(dt,0,.055);
 for(const a of actors){
  a.idleTime+=dt;let traveled=0,yawDelta=0;
  const external=!!goalFor,goal=external?goalFor(a):null;
  a.arrived=false;a.goalBlocked=false;
  if(goal){if(a.tx!==goal.x||a.tz!==goal.z){a.tx=goal.x;a.tz=goal.z;a.detourTime=0;a.stuck=0;}a.idleDelay=0;}
  if(drill){
   // On a deadline, alternate quarter and half turns without translation.
   a.speed=0;
   if(a.drillDelay>0){
    a.turnRate=approach(a.turnRate,0,9*dt);a.turnIntent=approach(a.turnIntent,0,dt*4);
    a.drillDelay=Math.max(0,a.drillDelay-dt);
    if(!a.drillDelay){const direction=a.drillIndex%2? -1:1,angle=a.drillIndex%3===2?Math.PI:Math.PI/2;a.drillYaw=wrap(a.yaw+direction*angle);a.drillIndex++;}
   }else {
    yawDelta=steer(a,a.drillYaw,dt);
    if(Math.abs(wrap(a.drillYaw-a.yaw))<.025&&Math.abs(a.turnRate)<.15)a.drillDelay=.9;
   }
  }else if(external&&!goal){
   a.speed=0;a.turnRate=approach(a.turnRate,0,9*dt);a.turnIntent=approach(a.turnIntent,0,dt*4);
  }else if(a.idleDelay>0){
   a.idleDelay=Math.max(0,a.idleDelay-dt);
   a.speed=approach(a.speed,0,3*dt);a.turnRate=approach(a.turnRate,0,9*dt);a.turnIntent=approach(a.turnIntent,0,dt*4);
   if(a.idleDelay===0)selectTarget(a,blocked);
  }else{
   const dx=a.tx-a.x,dz=a.tz-a.z,d=Math.hypot(dx,dz);
   if(d<.15&&external){
    a.speed=0;yawDelta=steer(a,goal.yaw??a.yaw,dt);
    a.arrived=Math.abs(wrap((goal.yaw??a.yaw)-a.yaw))<.08;
   }else if(d<.12){a.idleDelay=.65+next(a)*2.4;a.speed=0;}
   else{
    const goal=Math.atan2(dx,dz),heading=chooseHeading(a,actors,blocked,goal,d,dt);
    if(heading===null){a.speed=0;a.stuck+=dt;a.turnRate=approach(a.turnRate,0,9*dt);a.turnIntent=approach(a.turnIntent,0,dt*4);}
    else{
     yawDelta=steer(a,heading,dt);
     const err=Math.abs(wrap(heading-a.yaw));
     const align=clamp((1.0-err)/.75,0,1);
     const target=Math.min(a.preferredSpeed*align,Math.sqrt(2*1.6*Math.max(0,d-.07)),d/Math.max(dt,.001));
     a.speed=approach(a.speed,target,(target>a.speed?2:3.5)*dt);
     if(err>1.1)a.speed=0;
     const step=a.speed*dt;
     if(step>0){
      // Translation always follows the current rendered forward axis.
      const x=a.x+Math.sin(a.yaw)*step,z=a.z+Math.cos(a.yaw)*step;
      if(freeAt(a,actors,blocked,x,z)){a.x=x;a.z=z;traveled=step;a.stuck=0;}
      else{a.speed=0;a.detourTime=0;a.stuck+=dt;}
     }else if(err<.5)a.stuck+=dt;
    }
    if(a.stuck>.80){a.stuck=0;if(external)a.goalBlocked=true;else selectTarget(a,blocked);}
   }
  }
  // Speed-based walk blend rather than binary moving/stopped. A stationary
  // turn advances the same gait clock by angular travel, with a small step
  // blend; the feet move rather than a completely frozen idle pose pivoting.
  const ratio=clamp(traveled/(Math.max(a.walkSpeed,.01)*Math.max(dt,.001)),0,1);
  const desiredTurn=clamp(Math.abs(yawDelta)/(Math.max(dt,.001)*1.3),0,1)*(1-ratio);
  a.blend=approach(a.blend,ratio,dt*4);
  a.turnBlend=approach(a.turnBlend,desiredTurn,dt*5);
  a.walkTime+=traveled/Math.max(a.walkSpeed,.01)+Math.abs(yawDelta)*a.walkDuration/Math.PI*(1-ratio);
 }
}
const api={initialize,advance};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcLocomotion=api;
})(typeof globalThis!=='undefined'?globalThis:this);
