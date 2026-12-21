// Rig/clip reader for the approved, single-mesh glTF humanoid candidate subset.
// No DOM or GPU state here; tests exercise this exact evaluator in Node.
(function(root){
'use strict';
const assert=(v,m)=>{if(!v)throw Error(m)};
function glb(buffer){
  const v=new DataView(buffer);
  assert(v.getUint32(0,true)===0x46546c67&&v.getUint32(4,true)===2&&v.getUint32(8,true)===buffer.byteLength,'Invalid GLB');
  const jl=v.getUint32(12,true), j=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,jl)));
  assert(v.getUint32(16,true)===0x4e4f534a&&v.getUint32(24+jl,true)===0x004e4942,'Invalid chunks');
  const bin=28+jl, sizes={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}, ct={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array};
  function accessor(i){const a=j.accessors[i],b=j.bufferViews[a.bufferView],T=ct[a.componentType];assert(T&&!a.sparse&&!b.byteStride&&!a.normalized,'Unsupported accessor layout');return new T(buffer,bin+(b.byteOffset||0)+(a.byteOffset||0),a.count*sizes[a.type]);}
  function bytes(i){const b=j.bufferViews[i];return new Uint8Array(buffer,bin+(b.byteOffset||0),b.byteLength);}
  return {j,accessor,bytes};
}
const ID=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1], IDQ=[0,0,0,1];
function mul(a,b,out=new Float32Array(16)){for(let c=0;c<4;c++)for(let r=0;r<4;r++)out[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return out}
function transform(t,q){
 const [x,y,z,w]=q,xx=x*x,yy=y*y,zz=z*z,xy=x*y,xz=x*z,yz=y*z,wx=w*x,wy=w*y,wz=w*z;
 return new Float32Array([1-2*(yy+zz),2*(xy+wz),2*(xz-wy),0,2*(xy-wz),1-2*(xx+zz),2*(yz+wx),0,2*(xz+wy),2*(yz-wx),1-2*(xx+yy),0,t[0],t[1],t[2],1]);
}
function slerp(a,b,t){
 let d=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3],sign=d<0?-1:1;d=Math.min(1,Math.abs(d));
 let aa=1-t,bb=t*sign;if(d<.9995){const theta=Math.acos(d),s=Math.sin(theta);aa=Math.sin((1-t)*theta)/s;bb=Math.sin(t*theta)/s*sign;}
 const q=a.map((v,i)=>aa*v+bb*b[i]),l=Math.hypot(...q)||1;return q.map(v=>v/l);
}
function sample(s,time){
 const n=s.times.length, v=s.values, stride=s.stride;
 if(time<=s.times[0])return Array.from(v.subarray(0,stride));
 if(time>=s.times[n-1])return Array.from(v.subarray((n-1)*stride,n*stride));
 let lo=0,hi=n-1;while(hi-lo>1){const m=(hi+lo)>>1;if(s.times[m]<=time)lo=m;else hi=m;}
 const t=(time-s.times[lo])/(s.times[hi]-s.times[lo]),a=Array.from(v.subarray(lo*stride,(lo+1)*stride)),b=Array.from(v.subarray(hi*stride,(hi+1)*stride));
 return s.path==='rotation'?slerp(a,b,t):a.map((x,i)=>x+(b[i]-x)*t);
}
function rigOf(g){
 const {j,accessor}=g;assert(j.skins.length===1&&j.meshes.length===1&&j.meshes[0].primitives.length===1,'Expected one mesh and one skin');
 const skin=j.skins[0];assert(skin.joints.length===17,'Expected 17 joints');
 const nodes=j.nodes.map(n=>{assert(!n.matrix&&!n.scale,'Unexpected node transform');return {t:n.translation||[0,0,0],q:n.rotation||IDQ,children:n.children||[]};});
 const parent=new Int16Array(nodes.length).fill(-1);nodes.forEach((n,i)=>n.children.forEach(c=>{assert(parent[c]===-1,'Multiple parent');parent[c]=i;}));
 const inverse=accessor(skin.inverseBindMatrices);
 const clips={};for(const c of j.animations){
  let duration=0;const channels=c.channels.map(ch=>{const s=c.samplers[ch.sampler],times=accessor(s.input),values=accessor(s.output),stride=values.length/times.length,path=ch.target.path;
   assert(s.interpolation==='LINEAR'&&['translation','rotation','weights'].includes(path)&&stride===(path==='rotation'?4:path==='translation'?3:1),'Unsupported clip sampler');duration=Math.max(duration,times.at(-1));return {times,values,stride,path,node:ch.target.node};});
  clips[c.name]={duration,channels};
 }
 assert(clips.idle&&clips.walk,'Missing idle/walk');return {nodes,parent,joints:skin.joints,inverse,clips,byName:Object.fromEntries(j.nodes.map((n,i)=>[n.name,i]))};
}
function localPose(rig,clip,time){
 const t=rig.nodes.map(n=>n.t),q=rig.nodes.map(n=>n.q);let morph=0;
 if(clip){const c=rig.clips[clip];assert(c,'Unknown clip');const at=((time%c.duration)+c.duration)%c.duration;for(const s of c.channels){let v=sample(s,at);if(s.path==='rotation')q[s.node]=v;else if(s.path==='translation')t[s.node]=v;else morph=v[0];}}
 return {t,q,morph};
}
function qmul(a,b){const [x,y,z,w]=a,[i,j,k,l]=b;return [w*i+x*l+y*k-z*j,w*j-x*k+y*l+z*i,w*k+x*j-y*i+z*l,w*l-x*i-y*j-z*k];}
function eulerDegrees(v){
 const [x,y,z]=v.map(d=>d*Math.PI/360),sx=Math.sin(x),cx=Math.cos(x),sy=Math.sin(y),cy=Math.cos(y),sz=Math.sin(z),cz=Math.cos(z);
 return [sx*cy*cz-cx*sy*sz,cx*sy*cz+sx*cy*sz,cx*cy*sz-sx*sy*cz,cx*cy*cz+sx*sy*sz];
}
function pose(rig,clip,time,blend=null,overlay=null){
 const a=localPose(rig,clip,time),{t,q}=a,global=new Array(t.length);let morph=a.morph;
 if(blend&&blend.weight>0){const b=localPose(rig,blend.clip,blend.time),w=Math.min(1,blend.weight);for(let i=0;i<t.length;i++){t[i]=t[i].map((v,k)=>v+(b.t[i][k]-v)*w);q[i]=slerp(q[i],b.q[i],w);}morph+=(b.morph-morph)*w;}
 if(overlay)for(const [name,degrees] of Object.entries(overlay)){const i=rig.byName[name];if(i!==undefined)q[i]=qmul(q[i],eulerDegrees(degrees));}
 function world(i){if(global[i])return global[i];let local=transform(t[i],q[i]),parent=rig.parent[i];return global[i]=parent<0?local:mul(world(parent),local);}
 const matrices=new Float32Array(rig.joints.length*16);rig.joints.forEach((j,i)=>matrices.set(mul(world(j),rig.inverse.subarray(i*16,i*16+16)),i*16));return {matrices,morph};
}
function skinPoint(p,j,w,matrices,delta=[0,0,0],morph=0){
 const v=p.map((x,i)=>x+delta[i]*morph),out=[0,0,0];
 for(let k=0;k<4;k++){let a=j[k]*16;for(let i=0;i<3;i++)out[i]+=w[k]*(matrices[a+i]*v[0]+matrices[a+4+i]*v[1]+matrices[a+8+i]*v[2]+matrices[a+12+i]);}
 return out;
}
const api={glb,rigOf,pose,skinPoint,slerp,mul,transform};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcSkin=api;
})(typeof globalThis!=='undefined'?globalThis:this);
