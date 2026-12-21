// Single ownership ledger for the yard's finite physical objects.
// Every item is either at one surface or attached to one actor, never both.
(function(root){
'use strict';
function create(config){
 const items=new Map(config.stations.filter(s=>s.item).map(s=>[s.id,{id:s.id,key:s.item,kind:s.itemKind,source:s.source,delivery:s.delivery||s.source,place:'source',enabled:s.production?.supply!==0||s.itemKind==='tool',owner:null,held:false,transfers:0}]));
 function get(id){return items.get(id);}
 function reserve(id,owner){const i=get(id);if(!i||i.owner!==null)return false;i.owner=owner;return true;}
 function pickup(id,owner){const i=get(id);if(!i||i.owner!==owner||i.held)return false;i.held=true;return true;}
 function put(id,owner,alternate=true){const i=get(id);if(!i||i.owner!==owner||!i.held)return false;i.held=false;if(alternate&&i.kind==='resource'){i.place=i.place==='source'?'delivery':'source';i.transfers++;}return true;}
 function release(id,owner){const i=get(id);if(i&&i.owner===owner){i.held=false;i.owner=null;}}
 function surface(i){return i[i.place];}
 function destination(i){return i[i.place==='source'?'delivery':'source'];}
 return {items,get,reserve,pickup,put,release,surface,destination};
}
const ID=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],translation=(x,y,z)=>new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,x,y,z,1]);
function point(m,p){return [m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12],m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13],m[2]*p[0]+m[6]*p[1]+m[10]*p[2]+m[14]];}
function heldMatrix(skin,pose,rig,anchors,item,info){
 const hand=side=>pose.matrices.subarray(rig.joints.indexOf(rig.byName['hand.'+side])*16,rig.joints.indexOf(rig.byName['hand.'+side])*16+16);
 const Grip=typeof NpcGrip!=='undefined'?NpcGrip:require('./npc_grip.js');
 const L=hand('L'),R=hand('R'),right=Grip.anchor(anchors,'R',info,item.kind==='tool'),left=Grip.anchor(anchors,'L',info),lp=point(L,left),rp=point(R,right);
 if(info.carry==='one-hand'&&item.kind==='resource'){
  const b=info.bounds,mid=(b.min[0]+b.max[0])*.5,depth=(b.min[2]+b.max[2])*.5;
  // Small loose bundles sit upright on the right palm, not in mid-air
  // between widely spaced hands; use the same model-space base as placement.
  return translation(rp[0]-mid,rp[1]+.028-b.min[1],rp[2]+.015-depth);
 }
 if(item.kind==='tool'){
  // Match the actual cross-palm axis of the bent-finger grip. The
  // handle centre sits outside the palm pad by the authored shaft radius.
  const f=Grip.frame(anchors,'R'),x=f.across,y=f.normal.map(v=>-v),z=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]],rot=[...x,0,...y,0,...z,0,0,0,0,1],grip=info.grip.position;
  return skin.mul(skin.mul(skin.mul(R,translation(...right)),rot),translation(-grip[0],-grip[1],-grip[2]));
 }
 // Broad resources rest between both animated palms. Use the palm line
 // for roll/yaw, with world-up projected perpendicular to it.
 const d=lp.map((v,i)=>v-rp[i]),len=Math.hypot(...d)||1,x=d.map(v=>v/len);
 let z=[-x[2],0,x[0]],zl=Math.hypot(...z)||1;z=z.map(v=>v/zl);
 const y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];
 const c=lp.map((v,i)=>(v+rp[i])*.5),b=info.bounds,mid=(b.min[0]+b.max[0])*.5,depth=(b.min[2]+b.max[2])*.5;
 return skin.mul([x[0],x[1],x[2],0,y[0],y[1],y[2],0,z[0],z[1],z[2],0,c[0],c[1]+.022,c[2]+.075,1],translation(-mid,-b.min[1],-depth));
}
const api={create,heldMatrix,point,identity:ID};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcItems=api;
})(typeof globalThis!=='undefined'?globalThis:this);
