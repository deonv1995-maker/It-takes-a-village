// Optional village scene layer for the shared woodland benchmark renderer.
// Scene definitions are generated from the architecture manifest; the woodland
// route gets an empty scene, preserving its original distribution and inputs.
const villageActive=SCENE.layout.length>0;
function localXZ(x,z,t){let dx=x-t.x,dz=z-t.z,c=Math.cos(t.yaw),s=Math.sin(t.yaw);return [dx*c-dz*s,dx*s+dz*c]}
function extents(t){let a=SCENE.assets[t.asset];return [t.width||a.width||2,t.depth||a.depth||2]}
function footprintDistance(x,z,t){let [u,v]=localXZ(x,z,t),[w,d]=extents(t);let zones=SCENE.assets[t.asset].floorZones||[{x:0,z:0,width:w,depth:d}];return Math.min(...zones.map(q=>Math.hypot(Math.max(0,Math.abs(u-q.x)-q.width/2),Math.max(0,Math.abs(v-q.z)-q.depth/2))))}
function villageAvoid(x,z,pad=0){return villageActive&&(SCENE.layout.some(t=>footprintDistance(x,z,t)<pad)||farmAvoid(x,z,pad)||riverAvoid(x,z,pad))}
function villageTreeAvoid(x,z){return villageActive&&(((x/15)**2+((z-14)/21)**2<1)||villageAvoid(x,z,3.2))}
function villageGround(x,z,base){
 if(!villageActive)return base;
 if(SCENE.grade){const g=SCENE.grade;let d=Math.max(0,Math.abs(x-g.x)-g.width/2,Math.abs(z-g.z)-g.depth/2),f=Math.min(1,d/g.blend);f=f*f*(3-2*f);return g.height*(1-f)+base*f;}
 let nearest=null,dist=Infinity;
 for(let t of SCENE.layout){if(t.grounding===false||(!SCENE.assets[t.asset].floorHeight&&!SCENE.assets[t.asset].agricultural&&!SCENE.assets[t.asset].production))continue;let d=footprintDistance(x,z,t);if(d<dist){nearest=t;dist=d}}
 let farm=nearestParcel(x,z),isField=farm.parcel&&farm.distance<dist;
 if(isField){nearest=farm.parcel;dist=farm.distance}
 if(!nearest||dist>=4.5)return base;
 let pad=isField?2.6:1.75;let f=Math.max(0,Math.min(1,(dist-pad)/(4.5-pad)));f=f*f*(3-2*f);
 return rawHeight(nearest.x,nearest.z)*(1-f)+base*f
}
// Assets without explicit LODs keep the previous single-model behavior.
function sceneModels(a){return a.lods||[a.model]}
function sceneLOD(a,distance){return sceneModels(a).length>1&&distance>SCENE.lodDistance?1:0}
const sceneInstances=[];
function prepareVillage(){
 for(let t of SCENE.layout){
  let a=SCENE.assets[t.asset];sceneInstances.push({...t,a,y:t.elevation??surfaceHeight(t.x,t.z),angle:t.yaw,scale:1})
 }
}
// Multilevel surfaces require a reachable previous foot height; ground-only
// scenes retain the original floor behavior. Coordinates are local to each model.
const STEP_UP=.25;
function villageFloor(x,z,base,previous=base){
 let y=base;
 for(let t of sceneInstances){
  if(!t.a.floorHeight)continue;
  let [u,v]=localXZ(x,z,t);let zones=t.a.floorZones||[{x:0,z:0,width:t.a.width,depth:t.a.depth,height:t.a.floorHeight}];
  for(let q of zones){
   const pad=q.level?.015:.08;
   if(Math.abs(u-q.x)>q.width/2+pad||Math.abs(v-q.z)>q.depth/2+pad)continue;
   const height=t.y+q.height+(q.riseZ||0)*Math.max(-.5,Math.min(.5,(v-q.z)/q.depth))+(q.riseX||0)*Math.max(-.5,Math.min(.5,(u-q.x)/q.width));
   if(!q.level||height<=previous+STEP_UP)y=Math.max(y,height);
  }
 }
 return y;
}
function villageBlocked(x,z,feet=null){
 for(let t of sceneInstances){
  let [u,v]=localXZ(x,z,t);
  if(t.radius&&Math.hypot(u,v)<t.radius+.33)return true;
  if(t.a.colliders){
   let localFeet=feet===null?t.a.floorHeight||0:feet-t.y;
   for(let box of t.a.colliders){
    let min=box.minY??-Infinity,max=box.maxY??Infinity;
    if(box.rampX){let [a,b,low,high]=box.rampX;let h=low+(high-low)*Math.max(0,Math.min(1,(u-a)/(b-a)));min=h-.18;max=h+1.1}
    if(localFeet<min||localFeet>=max)continue;
    let [a,b]=localXZ(u,v,box);if(Math.abs(a)<box.halfX+.30&&Math.abs(b)<box.halfZ+.30)return true
   }
  }else if(t.asset==='fence'||t.asset==='gate'){let [w,d]=extents(t);if(Math.abs(u)<w/2+.25&&Math.abs(v)<d/2+.25)return true}
 }
 return false;
}
function submitVillage(){
 let tris=0,count=0;
 for(let t of sceneInstances){let distance=Math.hypot(t.x-px,t.z-pz);if(distance>83)continue;let g=groups[t.asset+sceneLOD(t.a,distance)];if(!g)continue;g.placements.push(t.x,t.y,t.z,t.angle,1);tris+=g.triangles;count++}
 return {tris,count};
}
