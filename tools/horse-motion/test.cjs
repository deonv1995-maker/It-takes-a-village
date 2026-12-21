const assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),H=require('./motion.js');
function load(lod){const raw=fs.readFileSync(path.resolve(__dirname,'../../art/equine-master/models/master-horse-lod'+lod+'.glb')),n=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+n)),bin=28+n;function arr(i){let a=j.accessors[i],b=j.bufferViews[a.bufferView],T={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];return new T(raw.buffer,raw.byteOffset+bin+(b.byteOffset||0)+(a.byteOffset||0),a.count*({SCALAR:1,VEC3:3}[a.type]))}const p=j.meshes[0].primitives[0];return [arr(p.attributes.POSITION),arr(p.attributes.NORMAL),arr(p.indices)]}
for(const mode of Object.keys(H.gaits)){
 const g=H.gaits[mode];let airborne=0;
 for(let i=0;i<1000;i++){
  const a=H.pose(i/1000*g.cycle,mode),support=a.feet.filter(f=>f.stance).map(f=>f.name);
  assert(a.feet.every(f=>f.clipping<1e-5));
  for(const f of a.feet){const [h,j,k]=[f.hip,f.joint,f.ankle],cross=(k[1]-h[1])*(j[2]-h[2])-(k[2]-h[2])*(j[1]-h[1]);assert(f.name.includes('fore')?cross<0:cross>0,'anatomical bend direction');}
  if(mode==='walk')assert(support.length>=2);
  if((mode==='canter'||mode==='gallop')&&!support.length)airborne++;
  else if(mode==='trot'){assert(support.length===0||support.join(',')==='Left hind,Right fore'||support.join(',')==='Left fore,Right hind');if(!support.length)airborne++}
 }
 if(mode!=='walk')assert(airborne>0);
 if(mode==='canter'||mode==='gallop')assert(new Set(g.offset).size===(mode==='canter'?3:4));
 for(let a=0;a<g.duty-.01;a+=.01){const b=a+.009;assert(Math.abs(H.foot(a,mode).z+g.stride*a-H.foot(b,mode).z-g.stride*b)<1e-8)}
}
for(const [a,b] of [['walk','trot'],['trot','canter'],['canter','gallop'],['gallop','walk']]){
 const first=H.gaits[a],last=H.gaits[b];let previous=first.speed;
 for(let k=0;k<=20;k++){const g=H.mixGait(a,b,k/20);
 assert((g.speed-previous)*(last.speed-first.speed)>=-1e-10);previous=g.speed;
 for(let i=0;i<36;i++){const p=H.pose(i/36*g.cycle,g);assert(p.feet.every(f=>f.clipping<1e-5));assert(p.transforms.every(t=>Object.values(t).every(Number.isFinite)))}
 }
}
for(let lod=0;lod<2;lod++){
 const [src,norm,idx]=load(lod),bind=H.bind(src),p=new Float32Array(src.length),n=new Float32Array(norm.length);
 for(let i=0;i<bind.weights.length;i+=3)assert(Math.abs(bind.weights[i]+bind.weights[i+1]+bind.weights[i+2]-1)<1e-6);
 for(const mode of [...Object.keys(H.gaits),...Object.keys(H.actions)]){
 let minY=1,maxMove=0,maxStretch=1,muzzleMin=1,muzzleMax=0;
 const duration=H.gaits[mode]?.cycle||H.actions[mode];
 for(let k=0;k<100;k++){H.deform(src,norm,bind,H.pose(k/100*duration,mode),p,n);assert(p.every(Number.isFinite)&&n.every(Number.isFinite));
 if((mode==='graze'||mode==='drink')&&k>=36&&k<=72){let y=1;for(let i=0;i<src.length;i+=3)if(src[i+2]>1.02&&src[i+1]<1.65)y=Math.min(y,p[i+1]);muzzleMin=Math.min(muzzleMin,y);muzzleMax=Math.max(muzzleMax,y);}for(let i=0;i<p.length;i+=3){minY=Math.min(minY,p[i+1]);maxMove=Math.max(maxMove,Math.hypot(p[i]-src[i],p[i+1]-src[i+1],p[i+2]-src[i+2]));assert(Math.abs(Math.hypot(n[i],n[i+1],n[i+2])-1)<1e-5)}for(let i=0;i<idx.length;i+=3)for(let q=0;q<3;q++){let a=idx[i+q]*3,b=idx[i+(q+1)%3]*3,old=Math.hypot(src[a]-src[b],src[a+1]-src[b+1],src[a+2]-src[b+2]);if(old>.015){let next=Math.hypot(p[a]-p[b],p[a+1]-p[b+1],p[a+2]-p[b+2]);maxStretch=Math.max(maxStretch,next/old)}}}
 if(mode==='graze')assert(muzzleMin>-.02&&muzzleMax<.065,'grazing muzzle contact');
 if(mode==='drink')assert(muzzleMin>H.drinkTarget.y-.04&&muzzleMax<H.drinkTarget.y+.04,'drinking muzzle contact');
 assert(minY>-.045,'ground penetration');assert(maxMove>(mode==='stand'?.01:.15),'mesh not animated');assert(maxStretch<3,'excessive edge deformation '+maxStretch);console.log({mode,lod,triangles:idx.length/3,minY,maxMove,maxStretch,muzzleMin,muzzleMax});}
}
console.log('All four gait patterns, gradual speed interpolation, stationary actions, and both LOD checks passed.');
