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
function reachOrientedHand(skin,items,pose,rig,side,anchor,wrist,frame,forward,normal,target,weight){
 if(weight<.0001)return;
 const j=rig.joints.indexOf(rig.byName['hand.'+side]),m=pose.matrices.subarray(j*16,j*16+16);
 const f=frame.forward,n=frame.normal,c=cross(f,n),df=unit(sub(forward,scale(normal,dot(forward,normal)))),dn=unit(normal),dc=cross(df,dn);
 const from=[f,n,c],to=[df,dn,dc],rot=new Float32Array(16);rot[15]=1;
 for(let col=0;col<3;col++)for(let row=0;row<3;row++)rot[col*4+row]=to.reduce((v,axis,i)=>v+axis[row]*from[i][col],0);
 // Solve to the wrist, not the palm. This prevents an oriented hand from
 // drifting off the forearm or stretching the wrist seam.
 const turn=skin.transform([0,0,0],skin.slerp(matrixQ(m),matrixQ(rot),weight)),offset=items.point(turn,sub(anchor,wrist));
 solveArm(skin,items,pose,rig,side,wrist,sub(target,offset),weight);
 const p=items.point(m,wrist),translation=sub(p,items.point(turn,wrist));turn[12]=translation[0];turn[13]=translation[1];turn[14]=translation[2];pose.matrices.set(turn,j*16);
}
function gripTarget(info,anchors,side,tool=false){
 const b=info.bounds,mid=(b.min[0]+b.max[0])*.5,depth=(b.min[2]+b.max[2])*.5;
 if(tool)return info.grip.position;
 if(info.carry==='one-hand')return [mid,b.min[1]-.025,depth-.015];
 const spread=Math.min((b.max[0]-b.min[0])*.38,Math.max(Math.abs(anchors['palm.R'][0]),.16)*.80);
 return [mid+(side==='L'?1:-1)*spread,b.min[1]-.018,depth-(b.max[2]-b.min[2])*.20];
}
function contact(skin,items,pose,rig,anchors,item,info,a,ground){
 const t=a.activity;if(!t||!item)return null;
 const Grip=typeof NpcGrip!=='undefined'?NpcGrip:require('./npc_grip.js');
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
 else {if(item.held&&item.kind==='tool')pose.grip=[0,1];return item.held?carry:null;}
 const tool=item.kind==='tool',single=tool||info.carry==='one-hand',sides=single?['R']:['L','R'];
 // Smooth finger closure just before lift, and release after the prop is supported.
 const close=action==='pickup'?smooth((phase-timing.contact*.54)/(timing.contact*.46)):action==='place'?1-smooth((phase-timing.release)/(timing.placeEnd-timing.release)):1;
 const strength=tool?1:info.carry==='one-hand'?.82:.62;
 pose.grip=[single?0:close*strength,close*strength];
 const axis=i=>unit(Array.from(matrix.subarray(i*4,i*4+3)));
 for(const side of sides){
  const f=Grip.frame(anchors,side),anchor=Grip.anchor(anchors,side,info,tool),normal=tool?scale(axis(1),-1):axis(1),forward=tool?scale(cross(normal,axis(0)),Math.sign(dot(cross(f.forward,f.normal),f.across))||1):axis(2);
  reachOrientedHand(skin,items,pose,rig,side,anchor,anchors['wrist.'+side],f,forward,normal,items.point(matrix,gripTarget(info,anchors,side,tool)),w);
 }
 return item.held?matrix:null;
}
const api={timing,smooth,solveArm,contact,surfaceMatrix,blendRigid,gripTarget};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcContact=api;
})(typeof globalThis!=='undefined'?globalThis:this);
