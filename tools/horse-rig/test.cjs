const fs=require('fs'),path=require('path'),assert=require('assert/strict'),R=require('./rig.js');
function load(lod){const raw=fs.readFileSync(path.resolve(__dirname,'../../art/equine-master/models/master-horse-lod'+lod+'.glb')),n=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+n)),bin=28+n;function arr(i){const a=j.accessors[i],b=j.bufferViews[a.bufferView],T={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];return new T(raw.buffer,raw.byteOffset+bin+(b.byteOffset||0)+(a.byteOffset||0),a.count*({SCALAR:1,VEC3:3}[a.type]))}let p=j.meshes[0].primitives[0];return [arr(p.attributes.POSITION),arr(p.attributes.NORMAL),arr(p.indices)]}
assert.equal(R.neck.length,7);assert.equal(R.bones.length,37);for(let i=0;i<R.bones.length;i++)assert(R.bones[i].parent<i);
const modes=['rest','fore','hind','graze','drink','jaw'];
for(let lod=0;lod<2;lod++){const [src,norm,idx]=load(lod),b=R.bind(src),out=new Float32Array(src.length),on=new Float32Array(norm.length);
for(let i=0;i<b.weights.length;i+=b.count){let sum=0;for(let k=0;k<b.count;k++){assert(b.indices[i+k]<R.bones.length);sum+=b.weights[i+k]}assert(Math.abs(sum-1)<1e-6)}
for(let mode of modes){let minY=1,maxMove=0,maxStretch=1,muzzle=NaN;for(let i=0;i<=20;i++){
 const p=R.pose(mode,i/20);R.deform(src,norm,b,p,out,on);
 for(let j=0;j<p.joints.length;j++){const r=R.bones[j],s=p.joints[j];const dist=(a,b)=>Math.hypot(...b.map((z,k)=>z-a[k]));assert(Math.abs(dist(r.a,r.b)-dist(s.a,s.b))<1e-9)}
 for(let j=0;j<out.length;j+=3){assert(Number.isFinite(out[j]+out[j+1]+out[j+2]));assert(Math.abs(Math.hypot(on[j],on[j+1],on[j+2])-1)<1e-4);minY=Math.min(minY,out[j+1]);maxMove=Math.max(maxMove,Math.hypot(out[j]-src[j],out[j+1]-src[j+1],out[j+2]-src[j+2]));if(i===20&&src[j+2]>1.01&&src[j+1]<1.66)muzzle=Number.isNaN(muzzle)?out[j+1]:Math.min(muzzle,out[j+1]);}
 for(let j=0;j<idx.length;j+=3)for(let k=0;k<3;k++){const a=idx[j+k]*3,b=idx[j+(k+1)%3]*3;let d=Math.hypot(src[a]-src[b],src[a+1]-src[b+1],src[a+2]-src[b+2]);if(d>.015)maxStretch=Math.max(maxStretch,Math.hypot(out[a]-out[b],out[a+1]-out[b+1],out[a+2]-out[b+2])/d)}
}console.log({lod,mode,minY,maxMove,maxStretch,muzzle});assert(minY>-.01);assert(maxStretch<3.5);if(mode==='graze')assert(muzzle>=-.01&&muzzle<.05);if(mode==='drink')assert(Math.abs(muzzle-.15)<.025);if(mode==='rest')assert(maxMove<1e-6);
}}
module.exports={load};
