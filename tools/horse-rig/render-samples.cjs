const fs=require('fs'),path=require('path'),R=require('./rig.js');
const raw=fs.readFileSync(path.resolve(__dirname,'../../art/equine-master/models/master-horse-lod0.glb')),n=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+n)),bin=28+n;
function arr(i){const a=j.accessors[i],b=j.bufferViews[a.bufferView];return new Float32Array(raw.buffer,raw.byteOffset+bin+(b.byteOffset||0)+(a.byteOffset||0),a.count*3)}
const a=j.meshes[0].primitives[0].attributes,src=arr(a.POSITION),norm=arr(a.NORMAL),binding=R.bind(src),out=process.argv[2],p=new Float32Array(src.length),nn=new Float32Array(src.length);
fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'rest.bin'),Buffer.from(src.buffer,src.byteOffset,src.byteLength));
for(const mode of ['rest','fore','hind','graze','drink','jaw']){let pose=R.pose(mode,1);R.deform(src,norm,binding,pose,p,nn);fs.writeFileSync(path.join(out,mode+'.bin'),Buffer.from(p.buffer));fs.writeFileSync(path.join(out,mode+'.json'),JSON.stringify(pose.joints))}
