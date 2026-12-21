// Isolated skinned actor pass for the existing static woodland test renderer.
// The static renderer retains camera, terrain, controls and environment state.
function createNpcPass(gl,assets,decodeTexture,props={}){
 const VS=`#version 300 es
 precision highp float; precision highp int;
 in vec3 aPos; in vec3 aNorm; in vec2 aUV; in vec3 aColor;
 in uvec4 aJoint; in vec4 aWeight; in vec3 aDelta; in vec3 aGripDelta; in vec3 aGripNormal; in float aGripSide;
 uniform mat4 uVP; uniform mat4 uJoints[17]; uniform vec3 uOffset; uniform float uYaw; uniform float uMorph; uniform vec2 uGrip;
 out vec3 vN; out vec2 vUV; out vec3 vC; out vec3 vP;
 void main(){
 mat4 skin=aWeight.x*uJoints[aJoint.x]+aWeight.y*uJoints[aJoint.y]+aWeight.z*uJoints[aJoint.z]+aWeight.w*uJoints[aJoint.w];
 float s=sin(uYaw),c=cos(uYaw);mat3 rot=mat3(c,0.,-s,0.,1.,0.,s,0.,c);
 float grip=aGripSide>.5?uGrip.x:aGripSide<-.5?uGrip.y:0.;
 vec3 p=rot*(skin*vec4(aPos+aDelta*uMorph+aGripDelta*grip,1.)).xyz+uOffset;
 vN=normalize(rot*mat3(skin)*(aNorm+aGripNormal*grip));vUV=aUV;vC=aColor;vP=p;gl_Position=uVP*vec4(p,1.);
 }`;
 const FS=`#version 300 es
 precision highp float; in vec3 vN; in vec2 vUV; in vec3 vC; in vec3 vP;
 uniform sampler2D uTex; uniform float uActor; uniform vec3 uHair; uniform vec3 uEye; uniform float uCut; out vec4 frag;
 void main(){vec4 tex=texture(uTex,vUV);if(tex.a<uCut)discard;
 vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;
 float lit=.52+.48*max(0.,dot(n,normalize(vec3(.45,.85,.34))));
 vec3 pigment=tex.rgb*vC;
 // Hair and eyebrows share the dedicated atlas tile. Retain the original
 // strand variation but use the actor's pigment instead of the dark master.
 if(uActor>.5 && vUV.x>.5 && vUV.x<.75 && vUV.y<.25){
   float detail=dot(tex.rgb,vec3(.299,.587,.114));
   pigment=uHair*clamp(.56+detail*2.6,.56,1.35);
 }
 vec3 color=pigment*lit;float fog=1.-exp(-pow(length(vP-uEye)/66.,1.65));
 frag=vec4(mix(color,vec3(.62,.70,.65),fog*.91),1.);
 }`;
 function shader(type,source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;}
 const program=gl.createProgram();gl.attachShader(program,shader(gl.VERTEX_SHADER,VS));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,FS));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 const attrs=Object.fromEntries(['aPos','aNorm','aUV','aColor','aJoint','aWeight','aDelta','aGripDelta','aGripNormal','aGripSide'].map(k=>[k,gl.getAttribLocation(program,k)]));
 const u=Object.fromEntries(['uVP','uJoints[0]','uOffset','uYaw','uMorph','uGrip','uTex','uActor','uHair','uEye','uCut'].map(k=>[k,gl.getUniformLocation(program,k)]));
 const cache=new Map(),models=new Map(),propModels=new Map();
 function attr(name,data,n,integer=false){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);const loc=attrs[name];gl.enableVertexAttribArray(loc);if(integer)gl.vertexAttribIPointer(loc,n,data instanceof Uint8Array?gl.UNSIGNED_BYTE:gl.UNSIGNED_SHORT,0,0);else gl.vertexAttribPointer(loc,n,gl.FLOAT,false,0,0);}
 async function load(key,lod){
   const info=assets[key].lods[lod],url=info.url,r=await fetch(url);if(!r.ok)throw Error('Unable to load '+url);
   const g=NpcSkin.glb(await r.arrayBuffer()),{j,accessor,bytes}=g,rig=NpcSkin.rigOf(g),p=j.meshes[0].primitives[0],a=p.attributes,mat=j.materials[p.material],image=j.images[j.textures[mat.pbrMetallicRoughness.baseColorTexture.index].source];
   if(!cache.has(info.atlas))cache.set(info.atlas,decodeTexture(bytes(image.bufferView),image.mimeType,true));const texture=await cache.get(info.atlas);
   const vao=gl.createVertexArray();gl.bindVertexArray(vao);const pos=accessor(a.POSITION),uv=accessor(a.TEXCOORD_0),idx=accessor(p.indices),joints=accessor(a.JOINTS_0),weights=accessor(a.WEIGHTS_0);
   const garment=assets[key].gender==='female'?NpcGrip.repairSleeves(pos,uv,idx,joints,weights,rig,assets[key].height):{joints,weights};
   attr('aPos',pos,3);attr('aNorm',accessor(a.NORMAL),3);attr('aUV',accessor(a.TEXCOORD_0),2);attr('aColor',accessor(a.COLOR_0),3);attr('aJoint',garment.joints,4,true);attr('aWeight',garment.weights,4);attr('aDelta',p.targets?.[0]?.POSITION!==undefined?accessor(p.targets[0].POSITION):new Float32Array(pos.length),3);
   const grip=NpcGrip.morph(pos,accessor(a.NORMAL),accessor(a.TEXCOORD_0),assets[key].anchors);attr('aGripDelta',grip.delta,3);attr('aGripNormal',grip.normalDelta,3);attr('aGripSide',grip.sideMask,1);
   if(idx.length!==info.triangles*3)throw Error('Triangle count mismatch');
   const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW);
   gl.bindVertexArray(null);models.set(key+':'+lod,{vao,rig,texture,count:idx.length,type:idx instanceof Uint16Array?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,triangles:idx.length/3,cut:mat.alphaCutoff??0});
 }
 async function loadProp(key){
  const info=props[key],r=await fetch(info.url);if(!r.ok)throw Error('Unable to load '+info.url);
  const g=NpcSkin.glb(await r.arrayBuffer()),{j,accessor,bytes}=g,parts=[];
  // Equipment is a multi-material mesh. Each primitive has its own geometry,
  // material and sampler; texture sharing is keyed by image bytes AND wrapping.
  if(!j.meshes.length||j.meshes.length!==1)throw Error('Unsupported equipment mesh '+key);
  for(const p of j.meshes[0].primitives){
   const a=p.attributes,mat=j.materials[p.material],t=j.textures[mat.pbrMetallicRoughness.baseColorTexture.index],im=j.images[t.source],sampler=j.samplers[t.sampler],clamp=sampler.wrapS===33071,cacheKey=info.atlases[t.source]+':'+sampler.wrapS+':'+sampler.wrapT;
   if(!cache.has(cacheKey))cache.set(cacheKey,decodeTexture(bytes(im.bufferView),im.mimeType,clamp));
   const texture=await cache.get(cacheKey),vao=gl.createVertexArray();gl.bindVertexArray(vao);
   const pos=accessor(a.POSITION),n=pos.length/3,weights=new Float32Array(n*4);for(let i=0;i<n;i++)weights[i*4]=1;
   attr('aPos',pos,3);attr('aNorm',accessor(a.NORMAL),3);attr('aUV',accessor(a.TEXCOORD_0),2);attr('aColor',accessor(a.COLOR_0),3);attr('aJoint',new Uint16Array(n*4),4,true);attr('aWeight',weights,4);attr('aDelta',new Float32Array(pos.length),3);attr('aGripDelta',new Float32Array(pos.length),3);attr('aGripNormal',new Float32Array(pos.length),3);attr('aGripSide',new Float32Array(n),1);
   const idx=accessor(p.indices),ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW);gl.bindVertexArray(null);
   parts.push({vao,texture,count:idx.length,type:idx instanceof Uint8Array?gl.UNSIGNED_BYTE:idx instanceof Uint16Array?gl.UNSIGNED_SHORT:gl.UNSIGNED_INT,triangles:idx.length/3,cut:mat.alphaCutoff??0});
  }
  const triangles=parts.reduce((sum,p)=>sum+p.triangles,0);
  if(triangles!==info.triangles)throw Error('Incomplete equipment geometry '+key);
  propModels.set(key,{parts,triangles});
 }
 async function loadAll(progress){let done=0,total=Object.keys(assets).length*2+Object.keys(props).length;for(const key of Object.keys(assets))for(let lod=0;lod<2;lod++){await load(key,lod);progress(++done,total);}for(const key of Object.keys(props)){await loadProp(key);progress(++done,total);}}
 const keys=Object.keys(assets);
 // Stable appearance identities independent of animation or LOD. Palette
 // values are RGB in the existing renderer's colour space.
 const hairPalette={
  black:[.085,.064,.050], darkBrown:[.22,.135,.085],
  chestnut:[.42,.24,.125], auburn:[.58,.25,.12],
  blonde:[.79,.65,.37], ashBlonde:[.62,.55,.40],
  silver:[.61,.61,.57], grey:[.40,.40,.36]
 };
 const defaultHair={
  woodcutter:'chestnut', blacksmith:'darkBrown', fisher:'darkBrown',
  'farmer-woman':'blonde', herbalist:'auburn', seamstress:'black',
  'young-man':'ashBlonde','young-woman':'chestnut',
  'elder-man':'grey','elder-woman':'silver','village-child':'blonde'
 };
 const adultVariation=['darkBrown','auburn','blonde','black','chestnut','ashBlonde'];
 function hairFor(key,index){
   if(index<keys.length)return defaultHair[key]||'darkBrown';
   if(key.startsWith('elder'))return index%2?'grey':'silver';
   return adultVariation[(index%keys.length+Math.floor(index/keys.length)*2+Math.floor(index/keys.length/3))%adultVariation.length];
 }
 function layout(count,selected){const arr=[];if(selected){return [{key:selected,x:0,z:5,yaw:0,phase:0,hair:hairFor(selected,0),expression:NpcExpression.style(selected,0)}];}
   for(let i=0;i<count;i++){const row=Math.floor(i/6),col=i%6;arr.push({key:keys[i%keys.length],x:(col-2.5)*2.05,z:6-row*2.7,yaw:((i%3)-1)*.24,phase:(i%4)*.25,hair:hairFor(keys[i%keys.length],i),expression:NpcExpression.style(keys[i%keys.length],i)});}return arr;
 }
 function draw({actors,eye,vp,time,clip,lodMode,ground,yaw,previousProgram,hairOverride='auto',natural=true,activities=false,itemLedger=null}){
  const stats={actors:0,near:0,far:0,triangles:0,draws:0,poses:0,props:0};const poses=new Map();
  gl.useProgram(program);gl.activeTexture(gl.TEXTURE0);gl.uniform1i(u.uTex,0);gl.uniformMatrix4fv(u.uVP,false,vp);gl.uniform3fv(u.uEye,eye);
  const propJoints=new Float32Array(17*16);
  function drawProp(item,matrix,offset,angle){
   const m=propModels.get(item.key);if(!m)return;
   propJoints.set(matrix,0);gl.uniform1f(u.uActor,0);gl.uniformMatrix4fv(u['uJoints[0]'],false,propJoints);
   gl.uniform1f(u.uMorph,0);gl.uniform2fv(u.uGrip,[0,0]);gl.uniform3fv(u.uOffset,offset);gl.uniform1f(u.uYaw,angle);
   for(const p of m.parts){gl.uniform1f(u.uCut,p.cut);gl.bindTexture(gl.TEXTURE_2D,p.texture);gl.bindVertexArray(p.vao);gl.drawElements(gl.TRIANGLES,p.count,p.type,0);}
   stats.props++;stats.draws+=m.parts.length;stats.triangles+=m.triangles;
  }
  if(itemLedger)for(const item of itemLedger.items.values()){
   const drawSurface=s=>{if(Math.hypot(s.x-eye[0],s.z-eye[2])<45)drawProp(item,NpcItems.identity,[s.x,s.y+ground(s.x,s.z),s.z],s.yaw);};
   if(!item.held&&item.enabled!==false)drawSurface(itemLedger.surface(item));
   // Retain a representative delivered batch when the next source batch is staged.
   if(item.displayStock&&item.place==='source')drawSurface(item.delivery);
  }
  for(const a of actors){
   const dx=a.x-eye[0],dz=a.z-eye[2],dist=Math.hypot(dx,dz),facing=(dx*Math.sin(yaw)-dz*Math.cos(yaw))/Math.max(.01,dist);
   if(dist>45||(dist>6&&facing<-.28))continue;
   const lod=lodMode==='near'?0:lodMode==='far'?1:dist<12?0:1,m=models.get(a.key+':'+lod);if(!m)continue;
   // Variation is a small additive layer on the upper body; no extra
   // draw, mesh, animation clip, or modification of the planted-leg goals.
   let pose,overlay=null;
   if(natural){
    const walkWeight=clip==='wander'?a.blend:clip==='walk'?1:0;
    const walkClock=clip==='wander'?a.walkTime:time+a.phase*m.rig.clips.walk.duration;
    overlay=NpcExpression.sample(a.expression,time,walkClock/m.rig.clips.walk.duration,walkWeight,clip==='wander'?a.speed/Math.max(.01,a.walkSpeed):1,clip==='wander'?a.turnIntent:0);
   }
   if(activities){
    // Don't layer casual arm gestures over intentional pickup/carry/hammer poses.
    const action=a.activity?.action,w=a.activity?.weight||0;
    if(overlay&&action&&action!=='rest')for(const name of Object.keys(overlay))if(/^(upperArm|forearm|hand)\./.test(name))overlay[name]=overlay[name].map(v=>v*(1-w));
    overlay=NpcBehavior.merge(overlay,NpcBehavior.overlay(a.activity,time));
   }
   if(clip==='wander'){
    const gait=Math.max(a.blend,.42*a.turnBlend);
    pose=gait<.001?NpcSkin.pose(m.rig,'idle',a.idleTime,null,overlay):
      NpcSkin.pose(m.rig,'walk',a.walkTime,{clip:'idle',time:a.idleTime,weight:1-gait},overlay);stats.poses++;
   }else{
    const id=a.key+':'+lod+':'+a.phase;
    pose=natural?null:poses.get(id);if(!pose){pose=NpcSkin.pose(m.rig,clip,time+a.phase*m.rig.clips[clip].duration,null,overlay);if(!natural)poses.set(id,pose);stats.poses++;}
   }
   const carried=itemLedger&&activities&&a.activity?.slot?itemLedger.get(a.activity.slot):null;
   const contactMatrix=carried&&carried.owner===a.activity.id?NpcContact.contact(NpcSkin,NpcItems,pose,m.rig,assets[a.key].anchors,carried,props[carried.key],a,ground):null;
   gl.uniform1f(u.uActor,1);gl.uniformMatrix4fv(u['uJoints[0]'],false,pose.matrices);gl.uniform1f(u.uMorph,pose.morph);gl.uniform2fv(u.uGrip,pose.grip||[0,0]);
   gl.uniform3fv(u.uOffset,[a.x,ground(a.x,a.z),a.z]);gl.uniform1f(u.uYaw,a.yaw);gl.uniform1f(u.uCut,m.cut);gl.uniform3fv(u.uHair,hairPalette[hairOverride]||hairPalette[a.hair]);
   gl.bindTexture(gl.TEXTURE_2D,m.texture);gl.bindVertexArray(m.vao);gl.drawElements(gl.TRIANGLES,m.count,m.type,0);
   stats.actors++;stats[lod?'far':'near']++;stats.triangles+=m.triangles;stats.draws++;
   if(contactMatrix)drawProp(carried,contactMatrix,[a.x,ground(a.x,a.z),a.z],a.yaw);
  }
  gl.bindVertexArray(null);gl.useProgram(previousProgram);return stats;
 }
 return {loadAll,layout,draw,models,propModels,hairPalette,textureCount:()=>cache.size};
}
