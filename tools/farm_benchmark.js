// Optional agricultural visual layer. Parcel/crop definitions are data, not gameplay.
// A field cell is a render instance of its crop/state model; no per-plant entity.
const FARM=SCENE.farm||null;
const parcelInstances=FARM?FARM.parcels.map(p=>({...p,width:p.columns*FARM.cellMeters,depth:p.rows*FARM.cellMeters,asset:FARM.crops[p.crop].variants[p.state]})):[];
const fieldInstances=[];
function parcelDistance(x,z,p){let [u,v]=localXZ(x,z,p);return Math.hypot(Math.max(0,Math.abs(u)-p.width/2),Math.max(0,Math.abs(v)-p.depth/2))}
function farmAvoid(x,z,pad){return parcelInstances.some(p=>parcelDistance(x,z,p)<pad)}
function nearestParcel(x,z){let parcel=null,distance=Infinity;for(let p of parcelInstances){let d=parcelDistance(x,z,p);if(d<distance){parcel=p;distance=d}}return {parcel,distance}}
function prepareFarm(){
 if(!FARM)return;
 let size=FARM.cellMeters;
 for(let p of parcelInstances){let c=Math.cos(p.yaw),s=Math.sin(p.yaw),y=rawHeight(p.x,p.z)+.025;for(let row=0;row<p.rows;row++)for(let col=0;col<p.columns;col++){
  let u=(col-(p.columns-1)/2)*size,v=(row-(p.rows-1)/2)*size;
  fieldInstances.push({parcel:p.id,asset:p.asset,x:p.x+c*u+s*v,z:p.z-s*u+c*v,y,angle:p.yaw+((row+col)%2?Math.PI:0)})
 }}
}
function submitFarm(){
 let tris=0,count=0;
 for(let t of fieldInstances){let dx=t.x-px,dz=t.z-pz,dist=Math.hypot(dx,dz);if(dist>65)continue;let facing=(dx*Math.sin(yaw)-dz*Math.cos(yaw))/Math.max(.01,dist);if(dist>12&&facing<-.25)continue;let g=groups[t.asset+0];if(!g)continue;g.placements.push(t.x,t.y,t.z,t.angle,1);tris+=g.triangles;count++}
 return {tris,count};
}
