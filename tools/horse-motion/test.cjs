const assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),H=require('./motion.js');
function load(lod){const raw=fs.readFileSync(path.resolve(__dirname,'../../art/equine-master/models/master-horse-lod'+lod+'.glb')),n=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+n)),bin=28+n;function arr(i){let a=j.accessors[i],b=j.bufferViews[a.bufferView],T={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];return new T(raw.buffer,raw.byteOffset+bin+(b.byteOffset||0)+(a.byteOffset||0),a.count*({SCALAR:1,VEC3:3}[a.type]))}const p=j.meshes[0].primitives[0];return [arr(p.attributes.POSITION),arr(p.attributes.NORMAL),arr(p.indices)]}
for(let i=0;i<1000;i++){let a=H.pose(i/1000*H.cycle);assert(a.feet.every(f=>f.clipping<1e-5&&f.lift>=-1e-5));assert(a.feet.filter(x=>x.stance).length>=2)}
// A stance point is locked in world coordinates at steady gait.
for(let a=0;a<H.duty-.01;a+=.01){let b=a+.009;assert(Math.abs(H.foot(a).z+H.stride*a-H.foot(b).z-H.stride*b)<1e-8)}
for(let lod=0;lod<2;lod++){
 const [src,norm,idx]=load(lod),bind=H.bind(src),p=new Float32Array(src.length),n=new Float32Array(norm.length);let minY=1,maxMove=0,maxStretch=1;
 for(let i=0;i<bind.weights.length;i+=3)assert(Math.abs(bind.weights[i]+bind.weights[i+1]+bind.weights[i+2]-1)<1e-6);
 for(let k=0;k<60;k++){H.deform(src,norm,bind,H.pose(k/60*H.cycle),p,n);assert(p.every(Number.isFinite)&&n.every(Number.isFinite));for(let i=0;i<p.length;i+=3){minY=Math.min(minY,p[i+1]);maxMove=Math.max(maxMove,Math.hypot(p[i]-src[i],p[i+1]-src[i+1],p[i+2]-src[i+2]));assert(Math.abs(Math.hypot(n[i],n[i+1],n[i+2])-1)<1e-5)}for(let i=0;i<idx.length;i+=3)for(let q=0;q<3;q++){let a=idx[i+q]*3,b=idx[i+(q+1)%3]*3,old=Math.hypot(src[a]-src[b],src[a+1]-src[b+1],src[a+2]-src[b+2]);if(old>.015){let next=Math.hypot(p[a]-p[b],p[a+1]-p[b+1],p[a+2]-p[b+2]);maxStretch=Math.max(maxStretch,next/old)}}}
 assert(minY>-.045,'ground penetration');assert(maxMove>.2,'mesh not animated');assert(maxStretch<3,'excessive edge deformation '+maxStretch);console.log({lod,triangles:idx.length/3,minY,maxMove,maxStretch});
}
console.log('Four beat cadence, steady stance lock and both LOD deformation checks passed.');
