const fs=require('fs'),path=require('path'),H=require('./motion.js');const input=path.resolve(__dirname,'../../art/equine-master/models/master-horse-lod0.glb'),out=process.argv[2];fs.mkdirSync(out,{recursive:true});const raw=fs.readFileSync(input),n=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+n)),bin=28+n;
function arr(i){let a=j.accessors[i],b=j.bufferViews[a.bufferView];return new Float32Array(raw.buffer,raw.byteOffset+bin+(b.byteOffset||0)+(a.byteOffset||0),a.count*3)}
const a=j.meshes[0].primitives[0].attributes,src=arr(a.POSITION),norm=arr(a.NORMAL),bind=H.bind(src),p=new Float32Array(src.length),nn=new Float32Array(src.length);fs.writeFileSync(path.join(out,'rest.bin'),Buffer.from(src.buffer,src.byteOffset,src.byteLength));
const mode=process.argv[3]||'walk',g=H.gaits[mode],duration=g?.cycle||H.actions[mode],frames=g?22:36;
fs.writeFileSync(path.join(out,'gait.json'),JSON.stringify({stride:g?.stride||0,cycle:duration,frames,mode,drinkTarget:H.drinkTarget}));
for(let i=0;i<frames;i++){H.deform(src,norm,bind,H.pose(i/frames*duration,mode),p,nn);fs.writeFileSync(path.join(out,'pose-'+i+'.bin'),Buffer.from(p.buffer));}
