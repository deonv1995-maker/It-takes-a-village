// Load-time finger flex morphs derived from the original anatomical landmarks.
// No additional skin joints, draw calls or animation clips. Hands can flex
// independently; wrist orientation is solved separately by NpcContact.
(function(root){
'use strict';
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,t)=>a.map(v=>v*t),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len=a=>Math.hypot(...a),unit=a=>mul(a,1/(len(a)||1)),clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),smooth=(a,b,v)=>{let t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t);};
function frame(anchors,side){
 const d=(f,j)=>anchors['finger.'+side+'.'+f+'.'+j],wr=anchors['wrist.'+side],kn=mul([2,3,4,5].map(f=>d(f,1)).reduce(add),.25),forward=unit(sub(kn,wr));
 let across=unit(sub(d(2,1),d(5,1)));across=unit(sub(across,mul(forward,dot(across,forward))));
 let normal=unit(cross(forward,across));if(dot(normal,sub(d(1,4),wr))<0)normal=mul(normal,-1);
 const center=add(add(wr,mul(sub(kn,wr),.65)),mul(normal,.009));
 return {forward,across,normal,center,width:len(sub(d(2,1),d(5,1))),kn,wr};
}
function spin(v,axis,angle){const c=Math.cos(angle),s=Math.sin(angle);return add(add(mul(v,c),mul(cross(axis,v),s)),mul(axis,dot(axis,v)*(1-c)));}
function morph(positions,normals,uv,anchors){
 const delta=new Float32Array(positions.length),normalDelta=new Float32Array(positions.length),sideMask=new Float32Array(positions.length/3);
 for(const side of ['L','R']){
  if(!anchors['finger.'+side+'.2.1'])continue;
  const f=frame(anchors,side),chains=[];
  for(let digit=1;digit<=5;digit++){
   const a=Array.from({length:4},(_,j)=>anchors['finger.'+side+'.'+digit+'.'+(j+1)]),segments=[];
   for(let j=0;j<3;j++){
    const v=sub(a[j+1],a[j]),dir=unit(v),target=digit===1?unit(add(f.normal,mul(unit(sub(f.kn,a[j])),.75))):f.normal;
    const axis=unit(cross(dir,target)),angle=(digit===1?[30,38,26]:[48,60,36])[j]*Math.PI/180;
    segments.push({p:a[j],v,l2:dot(v,v),axis,angle});
   }chains.push(segments);
  }
  for(let i=0;i<positions.length/3;i++){
   const p=Array.from(positions.subarray(3*i,3*i+3));
   if(uv[2*i]>=.5||uv[2*i+1]>=.5||len(sub(p,f.kn))>f.width*2.15)continue;
   let best=null,d2=Infinity;
   for(let d=0;d<5;d++)for(let j=0;j<3;j++){
    const s=chains[d][j],t=dot(sub(p,s.p),s.v)/s.l2,near=add(s.p,mul(s.v,clamp(t,0,1))),dist=dot(sub(p,near),sub(p,near));
    if(dist<d2){d2=dist;best={d,j,t};}
   }
   const radius=f.width*.29,distance=Math.sqrt(d2),root=chains[best.d][0],u=dot(sub(p,root.p),root.v)/root.l2;
   const gate=(1-smooth(radius*.66,radius*1.38,distance))*smooth(-.18,.32,u);
   if(gate<.0001)continue;
   // Each preceding joint rotates its distal segment. A fractional last
   // joint blends at the knuckle so adjacent triangles never split.
   let q=p,n=Array.from(normals.subarray(3*i,3*i+3));
   for(let j=best.j;j>=0;j--){
    const s=chains[best.d][j],amount=j===best.j?smooth(-.22,.32,best.t):1,angle=s.angle*amount;
    q=add(s.p,spin(sub(q,s.p),s.axis,angle));n=spin(n,s.axis,angle);
   }
   for(let j=0;j<3;j++){delta[i*3+j]=(q[j]-p[j])*gate;normalDelta[i*3+j]=(n[j]-normals[i*3+j])*gate;}
   sideMask[i]=side==='L'?1:-1;
  }
 }
 return {delta,normalDelta,sideMask};
}
function anchor(anchors,side,info,tool=false){
 if(!anchors['finger.'+side+'.2.1'])return anchors['palm.'+side];
 const f=frame(anchors,side);return tool?add(f.center,mul(f.normal,info.gripRadius??.018)):f.center;
}
// The continuous female garment includes two long sleeves. Below the elbow
// these are disconnected from the skirt; identify them by actual mesh
// connectivity rather than guessing from the proximity of wrist and hip.
function repairSleeves(positions,uv,indices,joints,weights,rig,height){
 const n=positions.length/3,cut=-rig.inverse[rig.joints.indexOf(rig.byName['forearm.L'])*16+13]+height*.015;
 const parent=new Int32Array(n).fill(-1),seen=new Map();
 const valid=i=>parent[i]>=0;
 function find(i){while(parent[i]!==i){parent[i]=parent[parent[i]];i=parent[i];}return i;}
 function join(a,b){const x=find(a),y=find(b);if(x!==y)parent[y]=x;}
 for(let i=0;i<n;i++)if(uv[i*2]>.5&&uv[i*2]<.75&&uv[i*2+1]>.25&&uv[i*2+1]<.5&&positions[i*3+1]<cut){
  parent[i]=i;const key=Array.from(positions.subarray(i*3,i*3+3),v=>v.toFixed(5)).join(',');
  if(seen.has(key))join(i,seen.get(key));else seen.set(key,i);
 }
 for(let i=0;i<indices.length;i+=3)for(let a=0;a<3;a++)for(let b=a+1;b<3;b++)if(valid(indices[i+a])&&valid(indices[i+b]))join(indices[i+a],indices[i+b]);
 const groups=new Map();
 for(let i=0;i<n;i++)if(valid(i)){const r=find(i);if(!groups.has(r))groups.set(r,[]);groups.get(r).push(i);}
 const outJ=new joints.constructor(joints),outW=new Float32Array(weights);let repaired=0,sleeves=0;
 for(const side of ['L','R']){
  const upper=rig.joints.indexOf(rig.byName['upperArm.'+side]),fore=rig.joints.indexOf(rig.byName['forearm.'+side]),hand=rig.joints.indexOf(rig.byName['hand.'+side]),sign=side==='L'?1:-1,ey=-rig.inverse[fore*16+13],wy=-rig.inverse[hand*16+13];
  for(const ids of groups.values()){
   // Excludes the skirt and apron islands, which span the centre line.
   if(ids.length<8||!ids.every(i=>positions[i*3]*sign>height*.035)||Math.min(...ids.map(i=>positions[i*3+1]))<wy-height*.09||Math.min(...ids.map(i=>positions[i*3+1]))>wy+height*.045)continue;
   sleeves++;
   for(const i of ids){
    const y=positions[i*3+1],t=smooth(ey-height*.055,ey+height*.055,y),o=i*4;
    // The cuff travels with the forearm, not the independently oriented
    // hand, and never acquires pelvis or opposite-side influence.
    outJ.set([fore,upper,fore,fore],o);outW.set([1-t,t,0,0],o);repaired++;
   }
  }
 }
 return {joints:outJ,weights:outW,repaired,sleeves};
}
const api={frame,morph,anchor,repairSleeves};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcGrip=api;
})(typeof globalThis!=='undefined'?globalThis:this);
