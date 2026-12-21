'use strict';
const $=id=>document.getElementById(id),canvas=$('canvas'),gl=canvas.getContext('webgl2',{antialias:true,alpha:false}),H=HorseMotion;
const modes=[...Object.keys(H.gaits),...Object.keys(H.actions)];
let running=true,paused=false,mode='walk',requested='walk',blend=1,t=0,phase=0,gait=H.gaits.walk,gaitFrom=gait,gaitTo='walk',transition=1,distance=0,azimuth=1.12,elevation=.14,detail=0,rate=1,drag=null,last=0,fps=0,lastStats=0;
function fail(message){
 const status=$('status');status.hidden=false;status.replaceChildren();
 const title=document.createElement('h2');title.textContent='Horse motion previews';
 const note=document.createElement('p');note.textContent=message+' — review the same mesh and animation as rendered clips.';
 const controls=document.createElement('div');controls.style.cssText='display:flex;gap:8px;justify-content:center;flex-wrap:wrap';
 const video=document.createElement('video');video.controls=true;video.loop=true;video.muted=true;video.playsInline=true;video.autoplay=true;video.style.cssText='width:min(96vw,720px);max-height:60vh;border-radius:12px';
 const buttons={};function choose(name){for(const [key,button] of Object.entries(buttons))button.setAttribute('aria-pressed',key===name);video.src=name+'-preview.mp4';video.play().catch(()=>{});}
 for(const name of modes){const b=document.createElement('button');b.textContent=name==='stand'?'Idle':name[0].toUpperCase()+name.slice(1);b.onclick=()=>choose(name);buttons[name]=b;controls.append(b)}
 const link=document.createElement('a');link.href='../';link.textContent='Asset Studio';status.append(title,note,controls,video,link);choose('walk');running=false;
}
function compile(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
function program(v,f){const p=gl.createProgram();gl.attachShader(p,compile(gl.VERTEX_SHADER,v));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,f));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p}
const vs='#version 300 es\nprecision highp float;layout(location=0)in vec3 aPos;layout(location=1)in vec3 aNorm;layout(location=2)in vec2 aUV;uniform mat4 vp;uniform vec3 offset;uniform highp int kind;out vec3 pos;out vec3 norm;out vec2 uv;void main(){pos=aPos+offset;norm=aNorm;uv=aUV;if(kind==2){pos.x+=aPos.y*.42;pos.z-=aPos.y*.30;pos.y=.006;}gl_Position=vp*vec4(pos,1.);}';
const fs='#version 300 es\nprecision highp float;in vec3 pos;in vec3 norm;in vec2 uv;uniform sampler2D coat;uniform highp int kind;out vec4 color;float hash(vec2 x){return fract(sin(dot(x,vec2(127.1,311.7)))*43758.5453);}void main(){if(kind==2){color=vec4(.17,.23,.15,1.);return;}if(kind==3){color=vec4(vec3(.35,.23,.13)*(.8+.2*max(0.,norm.y)),1.);return;}if(kind==4){color=vec4(.26,.43,.44,1.);return;}if(kind==1){vec2 c=pos.xz;float n=hash(floor(c*53.));float fine=hash(floor(c*131.));float stripe=(1.-smoothstep(0.,.05,abs(fract(c.y*.5)-.5)))*(1.-smoothstep(.02,.08,abs(abs(c.x)-1.6)));float trail=1.-smoothstep(.95,1.75,abs(c.x));vec3 grass=mix(vec3(.29,.38,.20),vec3(.40,.44,.25),n*.65+fine*.35);vec3 soil=mix(vec3(.39,.34,.23),vec3(.53,.46,.28),n);color=vec4(mix(mix(grass,soil,trail),vec3(.69,.62,.41),stripe*.75),1.);return;}vec3 N=normalize(norm);float diffuse=max(0.,dot(N,normalize(vec3(-.42,.83,.30))));vec3 albedo=texture(coat,uv).rgb;color=vec4(albedo*(.53+.60*diffuse),1.);}';
function mul(a,b){let o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o}
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>{let n=Math.hypot(...a);return a.map(x=>x/n)};
function look(e,c){let z=unit(sub(e,c)),x=unit(cross([0,1,0],z)),y=cross(z,x);return [x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1]}
function perspective(v,aspect,n=.08,f=90){let k=1/Math.tan(v/2);return [k/aspect,0,0,0,0,k,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0]}
function makeMesh(p,n,uv,i,dynamic=false){
 const vao=gl.createVertexArray();gl.bindVertexArray(vao);let buffers=[];
 for(const [at,arr,sz] of [[0,p,3],[1,n,3],[2,uv,2]]){const b=gl.createBuffer();buffers.push(b);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,arr,dynamic&&at<2?gl.DYNAMIC_DRAW:gl.STATIC_DRAW);gl.enableVertexAttribArray(at);gl.vertexAttribPointer(at,sz,gl.FLOAT,false,0,0);}
 const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,i,gl.STATIC_DRAW);gl.bindVertexArray(null);return {vao,buffers,count:i.length,type:i instanceof Uint32Array?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT};
}
// Simple inspection trough; its water plane shares the pose contact target.
function boxMesh(x,y,z,w,h,d){
 const p=[],n=[],uv=[],idx=[];
 const q=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];
 const faces=[[[0,3,2,1],[0,0,-1]],[[4,5,6,7],[0,0,1]],[[0,4,7,3],[-1,0,0]],[[1,2,6,5],[1,0,0]],[[3,7,6,2],[0,1,0]],[[0,1,5,4],[0,-1,0]]];
 for(const [face,norm] of faces){const offset=p.length/3;for(const j of face){const v=q[j];p.push(x+v[0]*w/2,y+v[1]*h/2,z+v[2]*d/2);n.push(...norm);uv.push(0,0);}idx.push(offset,offset+1,offset+2,offset,offset+2,offset+3);}
 return makeMesh(new Float32Array(p),new Float32Array(n),new Float32Array(uv),new Uint16Array(idx));
}
async function load(lod){
 const res=await fetch('../equine-master-models/master-horse-lod'+lod+'.glb');if(!res.ok)throw Error('Mesh download failed');const buf=await res.arrayBuffer(),v=new DataView(buf),n=v.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,n))),base=28+n;
 function arr(i){const a=j.accessors[i],b=j.bufferViews[a.bufferView],T={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType],s={SCALAR:1,VEC2:2,VEC3:3}[a.type];return new T(buf,base+(b.byteOffset||0)+(a.byteOffset||0),a.count*s)}
 let p=j.meshes[0].primitives[0],a=p.attributes,pos=arr(a.POSITION),norm=arr(a.NORMAL),uv=arr(a.TEXCOORD_0),idx=arr(p.indices),m=makeMesh(pos,norm,uv,idx,true);
 let im=j.images[j.textures[j.materials[p.material].pbrMetallicRoughness.baseColorTexture.index].source],b=j.bufferViews[im.bufferView],blob=new Blob([new Uint8Array(buf,base+(b.byteOffset||0),b.byteLength)],{type:im.mimeType}),image=await createImageBitmap(blob,{colorSpaceConversion:'none'});const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);image.close();return {...m,pos,norm,bind:H.bind(pos),p:new Float32Array(pos.length),n:new Float32Array(norm.length),texture};
}
async function main(){
 if(!gl)throw Error('WebGL 2 is unavailable');const prog=program(vs,fs);gl.useProgram(prog);const u=Object.fromEntries(['vp','offset','kind','coat'].map(x=>[x,gl.getUniformLocation(prog,x)]));gl.enable(gl.DEPTH_TEST);gl.clearColor(.49,.61,.53,1);gl.uniform1i(u.coat,0);
 const ground=makeMesh(new Float32Array([-30,0,-40,30,0,-40,30,0,40,-30,0,40]),new Float32Array([0,1,0,0,1,0,0,1,0,0,1,0]),new Float32Array(8),new Uint16Array([0,2,1,0,3,2]));const target=H.drinkTarget,wall=.035,top=target.y+.035;
 const trough=[boxMesh(0,.026,target.z,target.width,.05,target.depth),
 boxMesh(-(target.width-wall)/2,top/2,target.z,wall,top,target.depth),boxMesh((target.width-wall)/2,top/2,target.z,wall,top,target.depth),
 boxMesh(0,top/2,target.z-(target.depth-wall)/2,target.width,top,wall),boxMesh(0,top/2,target.z+(target.depth-wall)/2,target.width,top,wall)];
 const water=boxMesh(0,target.y-.002,target.z,target.width-wall*2,.004,target.depth-wall*2);
 const models=await Promise.all([load(0),load(1)]);$('status').hidden=true;
 function draw(m,kind,offset){gl.uniform1i(u.kind,kind);gl.uniform3fv(u.offset,offset);gl.bindVertexArray(m.vao);gl.drawElements(gl.TRIANGLES,m.count,m.type,0)}
 function frame(now){if(!running)return;let dt=Math.min(.05,(now-(last||now))/1000);last=now;if(dt>0)fps=fps?fps*.92+.08/dt:1/dt;
 if(!paused){
  const d=dt*rate;
  if(H.gaits[mode]&&H.gaits[requested]){
   if(gaitTo!==requested){gaitFrom=gait;gaitTo=requested;transition=0;}
   transition=Math.min(1,transition+d/1.25);
   gait=H.mixGait(gaitFrom,H.gaits[gaitTo],transition*transition*(3-2*transition));
   if(transition===1){mode=gaitTo;gait=H.gaits[mode];}
   blend=Math.min(1,blend+d*1.7);
  }else if(requested!==mode){
   blend=Math.max(0,blend-d*1.9);if(blend===0){mode=requested;t=0;phase=0;if(H.gaits[mode]){gait=H.gaits[mode];gaitTo=mode;transition=1;}}
  }else blend=Math.min(1,blend+d*1.7);
  t+=d;
  if(H.gaits[mode]){phase+=d/gait.cycle;distance+=gait.speed*d*blend;}

  if(mode==='rear'&&t>=H.rearDuration&&requested==='rear')setMode('stand');
 }
 const p=H.gaits[mode]?H.pose(phase*gait.cycle,gait,blend):H.pose(t,mode,blend),m=models[detail];H.deform(m.pos,m.norm,m.bind,p,m.p,m.n);for(const [i,arr] of [[0,m.p],[1,m.n]]){gl.bindBuffer(gl.ARRAY_BUFFER,m.buffers[i]);gl.bufferSubData(gl.ARRAY_BUFFER,0,arr);}
 let dpr=Math.min(devicePixelRatio||1,1.5),w=Math.round(canvas.clientWidth*dpr),h=Math.round(canvas.clientHeight*dpr);if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h}gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 // Follow the actual world-space travel; track markers remain fixed.
 const z=distance%20,center=[0,mode==='rear'?1.29:1.02,z],r=Math.max(4.25,4.0/Math.min(1,w/h)),eye=[r*Math.sin(azimuth)*Math.cos(elevation),center[1]+r*Math.sin(elevation),z+r*Math.cos(azimuth)*Math.cos(elevation)];
 gl.uniformMatrix4fv(u.vp,false,mul(perspective(.78,w/h),look(eye,center)));draw(ground,1,[0,0,z]);gl.bindTexture(gl.TEXTURE_2D,m.texture);draw(m,2,[0,0,z]);draw(m,0,[0,0,z]);if(mode==='drink'){for(const box of trough)draw(box,3,[0,0,z]);draw(water,4,[0,0,z]);}
 if(now-lastStats>200){$('stats').innerHTML='<b>'+Math.round(fps)+' FPS</b><br>'+m.count/3+' triangles<br>'+distance.toFixed(1)+' m travelled<br>'+((H.gaits[mode]&&transition<1)?mode+' → '+gaitTo:({walk:'Four-beat walk',trot:'Diagonal trot',canter:'Three-beat canter',gallop:'Four-beat gallop',rear:'Rearing',graze:'Grazing',drink:'Drinking',stand:'Relaxed idle'})[mode]);lastStats=now}requestAnimationFrame(frame);}
 requestAnimationFrame(frame);
}
function setMode(v){requested=v;for(const key of modes)$(key).setAttribute('aria-pressed',v===key)}
for(const name of modes)$(name).onclick=()=>setMode(name);$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Resume':'Pause';$('pause').setAttribute('aria-pressed',paused)};
$('side').onclick=()=>{azimuth=Math.PI/2;elevation=.07};$('angle').onclick=()=>{azimuth=1.12;elevation=.14};$('speed').onchange=e=>rate=Number(e.target.value);$('lod').onchange=e=>detail=Number(e.target.value);
$('reset').onclick=()=>{t=0;phase=0;distance=0;blend=1;mode='walk';gait=H.gaits.walk;gaitFrom=gait;gaitTo='walk';transition=1;setMode('walk');if(paused)$('pause').click();azimuth=1.12;elevation=.14};
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};canvas.onpointermove=e=>{if(!drag)return;azimuth-=(e.clientX-drag[0])*.009;elevation=Math.max(-.02,Math.min(.65,elevation+(e.clientY-drag[1])*.006));drag=[e.clientX,e.clientY]};canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail('3D context lost. Reload the studio to retry.')});main().catch(e=>{console.error(e);fail('Unable to start the horse studio: '+e.message)});
