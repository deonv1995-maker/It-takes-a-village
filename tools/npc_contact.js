// Local-space, rig-driven hand contact for the yard. Does not change leg IK,
// game ownership or simulation timing. Rigid rotations preserve bone lengths.
(function(root){
'use strict';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x);};
const timing={contact:.7,pickupEnd:1.55,release:.9,placeEnd:1.5,hammerEnd:4.7};
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),scale=(a,t)=>a.map(v=>v*t),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len=a=>Math.hypot(...a),unit=a=>scale(a,1/(len(a)||1)),mix=(a,b,w)=>a.map((v,i)=>v+(b[i]-v)*w);
const identityQ=[0,0,0,1];
function rotation(a,b){
 a=unit(a);b=unit(b);const d=dot(a,b);
 if(d>.999999)return identityQ;
 if(d<-.999999){const c=unit(cross(a,Math.abs(a[0])<.8?[1,0,0]:[0,1,0]));return [...c,0];}
 return unit([...cross(a,b),1+d]);
}
function matrixQ(m){
 const tr=m[0]+m[5]+m[10];let q;
 if(tr>0){const s=Math.sqrt(tr+1)*2;q=[(m[6]-m[9])/s,(m[8]-m[2])/s,(m[1]-m[4])/s,s/4];}
 else if(m[0]>m[5]&&m[0]>m[10]){const s=Math.sqrt(1+m[0]-m[5]-m[10])*2;q=[s/4,(m[4]+m[1])/s,(m[8]+m[2])/s,(m[6]-m[9])/s];}
 else if(m[5]>m[10]){const s=Math.sqrt(1+m[5]-m[0]-m[10])*2;q=[(m[4]+m[1])/s,s/4,(m[9]+m[6])/s,(m[8]-m[2])/s];}
 else {const s=Math.sqrt(1+m[10]-m[0]-m[5])*2;q=[(m[8]+m[2])/s,(m[9]+m[6])/s,s/4,(m[1]-m[4])/s];}
 return unit(q);
}
function blendRigid(skin,a,b,w){return skin.transform(mix([a[12],a[13],a[14]],[b[12],b[13],b[14]],w),skin.slerp(matrixQ(a),matrixQ(b),w));}
function surfaceMatrix(skin,s,a,ground){
 const dx=s.x-a.x,dz=s.z-a.z,c=Math.cos(a.yaw),sn=Math.sin(a.yaw),angle=s.yaw-a.yaw;
 return skin.transform([dx*c-dz*sn,s.y+ground(s.x,s.z)-ground(a.x,a.z),dx*sn+dz*c],[0,Math.sin(angle/2),0,Math.cos(angle/2)]);
}
function solveArm(skin,items,pose,rig,side,anchor,target,weight){
 const names=['upperArm.','forearm.','hand.'].map(n=>n+side),js=names.map(n=>rig.joints.indexOf(rig.byName[n]));
 if(js.some(j=>j<0))return Infinity;
 const mat=j=>pose.matrices.subarray(j*16,j*16+16),bind=j=>{const m=rig.inverse.subarray(j*16,j*16+16);return [-m[0]*m[12]-m[1]*m[13]-m[2]*m[14],-m[4]*m[12]-m[5]*m[13]-m[6]*m[14],-m[8]*m[12]-m[9]*m[13]-m[10]*m[14]];};
 const [uj,ej,hj]=js,S=items.point(mat(uj),bind(uj)),E=items.point(mat(ej),bind(ej)),P=items.point(mat(hj),anchor);
 target=mix(P,target,weight);const L1=len(sub(E,S)),L2=len(sub(P,E)),delta=sub(target,S),d=clamp(len(delta),Math.abs(L1-L2)+.0005,L1+L2-.0005),dir=unit(delta);
 if(len(delta)<.000001)return len(sub(P,target));
 let pole=sub(sub(E,S),scale(dir,dot(sub(E,S),dir)));
 if(len(pole)<.0001)pole=cross(dir,[0,0,1]);if(len(pole)<.0001)pole=cross(dir,[0,1,0]);
 const along=(L1*L1-L2*L2+d*d)/(2*d),height=Math.sqrt(Math.max(0,L1*L1-along*along)),newE=add(add(S,scale(dir,along)),scale(unit(pole),height)),newP=add(S,scale(dir,d));
 function rotateAt(origin,from,to,joints){
  const q=rotation(from,to),r=skin.transform([0,0,0],q),p=sub(origin,items.point(r,origin));r[12]=p[0];r[13]=p[1];r[14]=p[2];
  for(const j of joints)pose.matrices.set(skin.mul(r,mat(j)),j*16);
 }
 rotateAt(S,sub(E,S),sub(newE,S),[uj,ej,hj]);
 const after=items.point(mat(hj),anchor),elbow=items.point(mat(ej),bind(ej));
 rotateAt(elbow,sub(after,elbow),sub(newP,elbow),[ej,hj]);
 return len(sub(items.point(mat(hj),anchor),target));
}
function contact(skin,items,pose,rig,anchors,item,info,a,ground){
 const t=a.activity;if(!t||!item)return null;
 const action=t.action,phase=t.contactTime??0;
 const carry=items.heldMatrix(skin,pose,rig,anchors,item,info);let matrix=carry,w=0;
 if(action==='pickup'){
  const table=surfaceMatrix(skin,item.source,a,ground);
  w=smooth(phase/timing.contact);
  matrix=phase<=timing.contact?table:blendRigid(skin,table,carry,smooth((phase-timing.contact)/(timing.pickupEnd-timing.contact)));
 }else if(action==='place'){
  const table=surfaceMatrix(skin,item.kind==='tool'||t.returning?item.source:item.delivery,a,ground);
  matrix=blendRigid(skin,carry,table,smooth(phase/timing.release));
  w=phase<timing.release?1:1-smooth((phase-timing.release)/(timing.placeEnd-timing.release));
 }else if(action==='carry'&&item.kind==='resource')w=1;
 else return item.held?carry:null;
 const b=info.bounds,mid=(b.min[0]+b.max[0])*.5,depth=(b.min[2]+b.max[2])*.5;
 if(item.kind==='tool'||info.carry==='one-hand'){
  const grip=item.kind==='tool'?info.grip.position:[mid,b.min[1]-.018,depth];
  solveArm(skin,items,pose,rig,'R',anchors['palm.R'],items.point(matrix,grip),w);
 }else{
  const spread=Math.min((b.max[0]-b.min[0])*.38,Math.max(Math.abs(anchors['palm.R'][0]),.16)*.80);
  for(const side of ['L','R'])solveArm(skin,items,pose,rig,side,anchors['palm.'+side],items.point(matrix,[mid+(side==='L'?1:-1)*spread,b.min[1]-.015,depth]),w);
 }
 return item.held?matrix:null;
}
const api={timing,smooth,solveArm,contact,surfaceMatrix,blendRigid};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcContact=api;
})(typeof globalThis!=='undefined'?globalThis:this);
