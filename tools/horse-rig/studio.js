'use strict';
const $=id=>document.getElementById(id),canvas=$('canvas'),gl=canvas.getContext('webgl2',{antialias:true,alpha:false}),R=HorseRig;
const state={mode:'rest',view:'overlay',amount:1,playing:false,lod:0,azimuth:Math.PI/2,elevation:.08};
const modes=['rest','fore','hind','graze','drink','jaw'];
const titles={rest:'Neutral stance',fore:'Foreleg flex',hind:'Hind-leg flex',graze:'Grazing reach',drink:'Drinking reach',jaw:'Jaw flex'};
let running=false,drag=null,needsDraw=true,previous=0,elapsed=0;
function setMode(name){state.mode=name;state.amount=1;$('amount').value=100;$('amountText').textContent='100%';elapsed=0;needsDraw=true;updateFallback();}
function setView(name){state.view=name;needsDraw=true;updateFallback();}
function updateFallback(){if(!$('fallback').hidden){$('still').src=state.mode+'-'+state.view+'.jpg';$('still').alt=titles[state.mode]+' · '+state.view;}}
function fail(message){
 running=false;console.error(message);$('fallback').hidden=false;$('issue').textContent='3D preview unavailable: '+message+' — rendered endpoint poses are shown.';$('play').disabled=true;$('amount').disabled=true;$('lod').disabled=true;$('side').disabled=true;$('angle').disabled=true;updateFallback();
}
function compile(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
function program(v,f){const p=gl.createProgram();gl.attachShader(p,compile(gl.VERTEX_SHADER,v));gl.attachShader(p,compile(gl.FRAGMENT_SHADER,f));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p}

const vs=`#version 300 es
precision highp float;
precision highp int;
layout(location=0)in vec3 aPos;layout(location=1)in vec3 aNorm;layout(location=2)in vec2 aUV;
uniform mat4 vp;uniform highp int kind;
out vec3 norm;out vec2 uv;out vec3 pos;
void main(){pos=aPos;norm=aNorm;uv=aUV;gl_Position=vp*vec4(aPos,1.);}`;
const fs=`#version 300 es
precision highp float;
precision highp int;
in vec3 norm;in vec2 uv;in vec3 pos;uniform sampler2D coat;uniform highp int kind;out vec4 color;
void main(){if(kind==1){color=vec4(.37,.44,.31,1.);return;}vec3 N=normalize(norm),light=normalize(vec3(.6,.9,.3));float d=max(0.,dot(N,light));vec3 albedo=texture(coat,uv).rgb;color=vec4(albedo*(.55+.60*d),1.);}`;
const boneVS=`#version 300 es
precision highp float;precision highp int;
layout(location=0)in vec3 p;layout(location=1)in vec3 c;uniform mat4 vp;uniform float pointSize;out vec3 tint;
void main(){tint=c;gl_Position=vp*vec4(p,1.);gl_PointSize=pointSize;}`;
const boneFS=`#version 300 es
precision highp float;precision highp int;
in vec3 tint;out vec4 color;void main(){color=vec4(tint,1.);}`;
function mul(a,b){let o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)for(let k=0;k<4;k++)o[c*4+r]+=a[k*4+r]*b[c*4+k];return o}
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>{let n=Math.hypot(...a);return a.map(x=>x/n)};
function look(e,c){let z=unit(sub(e,c)),x=unit(cross([0,1,0],z)),y=cross(z,x);return [x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1]}
function perspective(v,aspect,n=.08,f=90){let k=1/Math.tan(v/2);return [k/aspect,0,0,0,0,k,0,0,0,0,(f+n)/(n-f),-1,0,0,2*f*n/(n-f),0]}
function makeMesh(p,n,uv,i,dynamic=false){
 const vao=gl.createVertexArray();gl.bindVertexArray(vao);let buffers=[];
 for(const [at,arr,sz] of [[0,p,3],[1,n,3],[2,uv,2]]){const b=gl.createBuffer();buffers.push(b);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,arr,dynamic&&at<2?gl.DYNAMIC_DRAW:gl.STATIC_DRAW);gl.enableVertexAttribArray(at);gl.vertexAttribPointer(at,sz,gl.FLOAT,false,0,0);}
 const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,i,gl.STATIC_DRAW);gl.bindVertexArray(null);return {vao,buffers,count:i.length,type:i instanceof Uint32Array?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT};
}
async function load(lod){
 const res=await fetch('../equine-master-models/master-horse-lod'+lod+'.glb');if(!res.ok)throw Error('Mesh download failed');const buf=await res.arrayBuffer(),v=new DataView(buf),n=v.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,n))),base=28+n;
 function arr(i){const a=j.accessors[i],b=j.bufferViews[a.bufferView],T={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType],s={SCALAR:1,VEC2:2,VEC3:3}[a.type];return new T(buf,base+(b.byteOffset||0)+(a.byteOffset||0),a.count*s)}
 let p=j.meshes[0].primitives[0],a=p.attributes,pos=arr(a.POSITION),norm=arr(a.NORMAL),uv=arr(a.TEXCOORD_0),idx=arr(p.indices),m=makeMesh(pos,norm,uv,idx,true);
 let im=j.images[j.textures[j.materials[p.material].pbrMetallicRoughness.baseColorTexture.index].source],b=j.bufferViews[im.bufferView],blob=new Blob([new Uint8Array(buf,base+(b.byteOffset||0),b.byteLength)],{type:im.mimeType}),image=await createImageBitmap(blob,{colorSpaceConversion:'none'});const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);image.close();return {...m,pos,norm,bind:R.bind(pos),p:new Float32Array(pos.length),n:new Float32Array(norm.length),texture};
}

const groups={body:[.97,.81,.43],neck:[.61,.93,.43],head:[.97,.88,.65],fore:[.22,.72,.98],hind:[1,.52,.24],tail:[.8,.67,.98]};
async function main(){
 if(!gl)throw Error('WebGL 2 is unavailable');
 const prog=program(vs,fs),bonesProg=program(boneVS,boneFS);
 const u=Object.fromEntries(['vp','kind','coat'].map(x=>[x,gl.getUniformLocation(prog,x)])),bu=Object.fromEntries(['vp','pointSize'].map(x=>[x,gl.getUniformLocation(bonesProg,x)]));
 const ground=makeMesh(new Float32Array([-8,0,-8,8,0,-8,8,0,8,-8,0,8]),new Float32Array([0,1,0,0,1,0,0,1,0,0,1,0]),new Float32Array(8),new Uint16Array([0,2,1,0,3,2]));
 const models=await Promise.all([load(0),load(1)]);
 const vao=gl.createVertexArray(),buffer=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,R.bones.length*2*6*4,gl.DYNAMIC_DRAW);
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,24,0);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.FLOAT,false,24,12);gl.bindVertexArray(null);
 const lines=new Float32Array(R.bones.length*2*6);
 function drawMesh(m,kind){gl.uniform1i(u.kind,kind);gl.bindVertexArray(m.vao);gl.drawElements(gl.TRIANGLES,m.count,m.type,0);}
 running=true;$('loading').hidden=true;
 function frame(now){
  if(!running)return;
  if(state.playing){elapsed+=Math.min(.05,(now-(previous||now))/1000);state.amount=.5-.5*Math.cos(elapsed*Math.PI/2);$('amount').value=Math.round(state.amount*100);$('amountText').textContent=Math.round(state.amount*100)+'%';needsDraw=true}
  previous=now;
  const dpr=Math.min(devicePixelRatio||1,1.7),w=Math.round(canvas.clientWidth*dpr),h=Math.round(canvas.clientHeight*dpr);if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h;needsDraw=true;}
  if(needsDraw&&w>0&&h>0){needsDraw=false;
   const p=R.pose(state.mode,state.amount),m=models[state.lod];R.deform(m.pos,m.norm,m.bind,p,m.p,m.n);
   for(const [i,a] of [[0,m.p],[1,m.n]]){gl.bindBuffer(gl.ARRAY_BUFFER,m.buffers[i]);gl.bufferSubData(gl.ARRAY_BUFFER,0,a);}
   const center=[0,1.02,0],r=Math.max(3.75,3.32/Math.min(1,w/h)),eye=[r*Math.sin(state.azimuth)*Math.cos(state.elevation),center[1]+r*Math.sin(state.elevation),r*Math.cos(state.azimuth)*Math.cos(state.elevation)],vp=mul(perspective(.82,w/h),look(eye,center));
   gl.viewport(0,0,w,h);gl.clearColor(.49,.60,.51,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);
   gl.useProgram(prog);gl.uniformMatrix4fv(u.vp,false,vp);gl.uniform1i(u.coat,0);drawMesh(ground,1);
   if(state.view!=='skeleton'){gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,m.texture);drawMesh(m,0);}
   if(state.view!=='model'){
    let offset=0;for(const joint of p.joints){for(const point of [joint.a,joint.b]){lines.set(point,offset);lines.set(groups[joint.group],offset+3);offset+=6}}
    gl.disable(gl.DEPTH_TEST);gl.useProgram(bonesProg);gl.uniformMatrix4fv(bu.vp,false,vp);gl.uniform1f(bu.pointSize,Math.max(5,5*dpr));gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferSubData(gl.ARRAY_BUFFER,0,lines);gl.drawArrays(gl.LINES,0,R.bones.length*2);gl.drawArrays(gl.POINTS,0,R.bones.length*2);
   }
   $('stats').textContent=R.bones.length+' bones · '+m.count/3+' triangles';
  }requestAnimationFrame(frame);
 }requestAnimationFrame(frame);
}
$('pose').onchange=e=>setMode(e.target.value);$('view').onchange=e=>setView(e.target.value);
$('amount').oninput=e=>{state.playing=false;$('play').textContent='Play pose test';state.amount=Number(e.target.value)/100;$('amountText').textContent=e.target.value+'%';needsDraw=true};
$('play').onclick=()=>{state.playing=!state.playing;elapsed=0;$('play').textContent=state.playing?'Pause':'Play pose test';};
$('lod').onchange=e=>{state.lod=Number(e.target.value);needsDraw=true};
$('side').onclick=()=>{state.azimuth=Math.PI/2;state.elevation=.08;needsDraw=true};
$('angle').onclick=()=>{state.azimuth=1.12;state.elevation=.18;needsDraw=true};
canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(!drag)return;state.azimuth-=(e.clientX-drag[0])*.009;state.elevation=Math.max(-.12,Math.min(.65,state.elevation+(e.clientY-drag[1])*.006));drag=[e.clientX,e.clientY];needsDraw=true};canvas.onpointerup=canvas.onpointercancel=()=>drag=null;
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail('Graphics context lost')});
main().catch(e=>{ $('loading').hidden=true;fail(e.message) });
