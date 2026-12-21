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
  a.route=[];a.routeCooldown=0;a.progressDistance=Infinity;a.noProgress=0;a.queueTime=0;a.yieldGoal=null;a.waitingForSpace=false;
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
// Local static-obstacle bypass, invoked only after repeated lack of progress.
// Dynamic actor collision remains in the existing forward-only steering.
function staticClear(blocked,x,z,tx,tz){
 const n=Math.max(1,Math.ceil(Math.hypot(tx-x,tz-z)/.22));
 for(let i=1;i<=n;i++)if(blocked(x+(tx-x)*i/n,z+(tz-z)*i/n))return false;return true;
}
function findBypass(a,blocked,tx,tz){
 const step=.52,origin=[a.x,a.z],todo=[{i:0,j:0,x:a.x,z:a.z,g:0,f:Math.hypot(tx-a.x,tz-a.z),parent:null}],best=new Map([['0,0',0]]);let visits=0;
 while(todo.length&&visits++<240){
  todo.sort((a,b)=>b.f-a.f);const p=todo.pop(),d=Math.hypot(tx-p.x,tz-p.z);
  if(p.parent&&staticClear(blocked,p.x,p.z,tx,tz)){const path=[];for(let n=p;n.parent;n=n.parent)path.unshift({x:n.x,z:n.z});return path;}
  for(const [di,dj] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]]){
   const i=p.i+di,j=p.j+dj,x=origin[0]+i*step,z=origin[1]+j*step,k=i+','+j,g=p.g+Math.hypot(di,dj)*step;
   if(Math.abs(i)>9||Math.abs(j)>9||Math.abs(x)>9.8||z< -13.8||z>11.8||g>=(best.get(k)??Infinity)||!staticClear(blocked,p.x,p.z,x,z))continue;
   best.set(k,g);todo.push({i,j,x,z,g,f:g+Math.hypot(tx-x,tz-z),parent:p});
  }
 }
 return [];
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
  a.idleTime+=dt;a.routeCooldown=Math.max(0,a.routeCooldown-dt);let traveled=0,yawDelta=0;
  const external=!!goalFor,requested=external?goalFor(a):null;
  // Idle bystanders may step aside, but never interrupt another assigned job.
  if(requested)a.yieldGoal=null;
  if(external&&!requested&&!a.yieldGoal){
   const requester=actors.find(b=>b!==a&&goalFor(b)&&Math.hypot(goalFor(b).x-a.x,goalFor(b).z-a.z)<.72&&Math.hypot(b.x-a.x,b.z-a.z)<3.2);
   if(requester){
    const base=Math.atan2(a.x-requester.x,a.z-requester.z);
    for(const angle of [0,1.1,-1.1,2.2,-2.2,Math.PI]){
     const heading=base+angle,x=a.x+Math.sin(heading)*1.25,z=a.z+Math.cos(heading)*1.25;
     if(freeAt(a,actors,blocked,x,z,.1)&&freeAt(a,actors,blocked,(x+a.x)/2,(z+a.z)/2)&&!actors.some(b=>{const g=goalFor(b);return g&&Math.hypot(g.x-x,g.z-z)<.9;})){
      a.yieldGoal={x,z,yaw:heading};break;
     }
    }
   }
  }
  const goal=requested||a.yieldGoal;
  a.waitingForSpace=false;
  a.arrived=false;a.goalBlocked=false;
  if(goal){if(a.tx!==goal.x||a.tz!==goal.z){a.tx=goal.x;a.tz=goal.z;a.route=[];a.routeCooldown=0;a.detourTime=0;a.stuck=0;a.progressDistance=Infinity;a.noProgress=0;a.queueTime=0;}a.idleDelay=0;}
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
   if(a.route.length&&Math.hypot(a.route[0].x-a.x,a.route[0].z-a.z)<.24){a.route.shift();a.progressDistance=Infinity;a.noProgress=0;a.detourTime=0;}
   const progress=a.route.length?Math.hypot(a.route[0].x-a.x,a.route[0].z-a.z):d;
   const occupied=!!requested&&d<3.0&&actors.some(b=>b!==a&&Math.hypot(b.x-goal.x,b.z-goal.z)<a.radius+b.radius+.12);
   if(external&&goal){
    if(progress<a.progressDistance-.12){a.progressDistance=progress;a.noProgress=0;}
    else a.noProgress+=dt;
    if(!occupied&&a.noProgress>1.65&&!a.routeCooldown&&d>.8&&!staticClear(blocked,a.x,a.z,a.tx,a.tz)){
     const route=findBypass(a,blocked,a.tx,a.tz);a.routeCooldown=3.5;
     if(route.length){a.route=route;a.detourTime=0;a.noProgress=0;a.progressDistance=Infinity;}
    }
    if(a.noProgress>4.0&&!occupied){a.queueTime=1.1;a.noProgress=0;a.progressDistance=progress;a.goalBlocked=true;}
   }
   if(occupied||a.queueTime>0){
    a.waitingForSpace=true;a.speed=0;a.detourTime=0;a.turnRate=approach(a.turnRate,0,9*dt);a.turnIntent=approach(a.turnIntent,0,dt*4);
    if(occupied){a.queueTime=0;if(a.noProgress>3){a.goalBlocked=true;a.noProgress=0;}}
    else a.queueTime=Math.max(0,a.queueTime-dt);
   }else if(d<.08&&external){
    a.speed=0;yawDelta=steer(a,goal.yaw??a.yaw,dt);
    a.arrived=Math.abs(wrap((goal.yaw??a.yaw)-a.yaw))<.08;if(!requested&&a.arrived){a.yieldGoal=null;a.arrived=false;}
   }else if(d<.12&&!external){a.idleDelay=.65+next(a)*2.4;a.speed=0;}
   else{
    const waypoint=a.route[0],wx=waypoint?waypoint.x-a.x:dx,wz=waypoint?waypoint.z-a.z:dz,goal=Math.atan2(wx,wz),heading=chooseHeading(a,actors,blocked,goal,Math.hypot(wx,wz),dt);
    if(heading===null){a.speed=0;a.stuck+=dt;a.turnRate=approach(a.turnRate,0,9*dt);a.turnIntent=approach(a.turnIntent,0,dt*4);}
    else{
     yawDelta=steer(a,heading,dt);
     const err=Math.abs(wrap(heading-a.yaw));
     const align=clamp((1.0-err)/.75,0,1);
     const target=Math.min(a.preferredSpeed*align,Math.sqrt(2*1.6*Math.max(0,d-(external?.035:.07))),d/Math.max(dt,.001));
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
const api={initialize,advance,findBypass};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcLocomotion=api;
})(typeof globalThis!=='undefined'?globalThis:this);
