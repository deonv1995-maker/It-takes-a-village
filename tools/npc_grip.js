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
const api={frame,morph,anchor};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcGrip=api;
})(typeof globalThis!=='undefined'?globalThis:this);
