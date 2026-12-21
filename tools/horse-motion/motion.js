// Alpha 11F.9 — isolated equine gait evaluator, metres, glTF +Y up/+Z forward.
// The approved static mesh and gameplay remain untouched. No DOM dependencies.
(function(root){
'use strict';
const TAU=2*Math.PI,clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),smooth=(a,b,v)=>{const t=clamp((v-a)/(b-a));return t*t*(3-2*t)};
const cycle=1.18,speed=.66,duty=.66,stride=cycle*speed,half=stride*duty/2;
const legs=[
 {name:'Left hind',side:-1,front:false,offset:0,hip:[-.18,.98,-.65],joint:[-.18,.49,-.775],ankle:[-.18,.135,-.715]},
 {name:'Left fore',side:-1,front:true,offset:.75,hip:[-.15,.95,.35],joint:[-.15,.52,.313],ankle:[-.15,.135,.342]},
 {name:'Right hind',side:1,front:false,offset:.5,hip:[.18,.98,-.65],joint:[.18,.49,-.775],ankle:[.18,.135,-.715]},
 {name:'Right fore',side:1,front:true,offset:.25,hip:[.15,.95,.35],joint:[.15,.52,.313],ankle:[.15,.135,.342]}
];
function foot(phase){const p=((phase%1)+1)%1;if(p<duty)return {z:half-stride*p,y:0,stance:true};const u=(p-duty)/(1-duty),w=3*u*u-2*u*u*u;return {z:-half+2*half*w-stride*(1-duty)*u*(1-u)*(1-2*u),y:.135*Math.sin(Math.PI*u)**2,stance:false};}
const len=(a,b)=>Math.hypot(b[1]-a[1],b[2]-a[2]);
function ik(hip,target,a,b){
 const dy=target[1]-hip[1],dz=target[2]-hip[2],raw=Math.hypot(dy,dz),d=clamp(raw,Math.abs(a-b)+.0001,a+b-.0001),uy=dy/raw,uz=dz/raw;
 const x=(a*a-b*b+d*d)/(2*d),h=Math.sqrt(Math.max(0,a*a-x*x));
 // The carpus/hock flexes toward the rear (-Z).
 return [[hip[0],hip[1]+uy*x-uz*h,hip[2]+uz*x+uy*h],[hip[0],hip[1]+uy*d,hip[2]+uz*d],raw-d];
}
function segment(a,b,c,d){
 const theta=Math.atan2(d[2]-c[2],d[1]-c[1])-Math.atan2(b[2]-a[2],b[1]-a[1]),co=Math.cos(theta),si=Math.sin(theta);
 return {co,si,dy:c[1]-a[1]*co+a[2]*si,dz:c[2]-a[1]*si-a[2]*co};
}
const identity={co:1,si:0,dy:0,dz:0};
function pose(t,mode='walk',blend=mode==='walk'?1:0){
 const phase=t/cycle,walk=clamp(blend),bob=walk*(-.056+.006*Math.sin(TAU*phase*2)),out=[{...identity,dy:bob}],feet=[];
 for(const leg of legs){
  const f=foot(phase+leg.offset),a=leg.hip,b=leg.joint,c=leg.ankle,H=[a[0],a[1]+bob,a[2]],C=[c[0],c[1]+f.y*walk,c[2]+f.z*walk];
  let [J,K,clipping]=ik(H,C,len(a,b),len(b,c));
  // Blend solved knee to the authored standing shape when idle.
  J=J.map((v,i)=>v*walk+(b[i]+(i===1?bob:0))*(1-walk));
  K=K.map((v,i)=>v*walk+C[i]*(1-walk));
  out.push(segment(a,b,H,J),segment(b,c,J,K),{...identity,dy:K[1]-c[1],dz:K[2]-c[2]});
  feet.push({name:leg.name,stance:f.stance,offset:K[2]-c[2],lift:K[1]-c[1],clipping:Math.abs(clipping)});
 }
 const angle=.035*Math.sin(t*1.7)+walk*.042*Math.sin(TAU*phase),pivot=[0,1.32,.43],head=segment(pivot,[0,2.0,.43],[0,1.32+bob,.43],[0,1.32+bob+Math.cos(angle),.43+Math.sin(angle)]);
 out.push(head);
 return {transforms:out,feet,bob,tail:.055*Math.sin(t*2.4)+.022*Math.sin(t*5.3)};
}
// Rest-space weights authored around the actual horse landmarks. All four legs
// are independent; distal vertices never mix with the opposite limb.
function bind(positions){
 const n=positions.length/3,indices=new Uint8Array(n*3),weights=new Float32Array(n*3),tail=new Float32Array(n);
 for(let i=0;i<n;i++){
  const x=positions[i*3],y=positions[i*3+1],z=positions[i*3+2],ix=i*3;
  const head=smooth(.40,.69,z)*smooth(1.27,1.63,y);
  if(head>.001){indices[ix]=0;indices[ix+1]=13;weights[ix]=1-head;weights[ix+1]=head;continue}
  tail[i]=(1-smooth(-1.06,-.88,z))*(1-smooth(.08,.155,Math.abs(x)))*(1-smooth(.95,1.36,y));
  const fore=z>0,legId=(x>0?2:0)+(fore?1:0),leg=legs[legId],base=1+3*legId;
  let influence=1-smooth(fore?.72:.74,fore?1.18:1.30,y);
  // Tail and barrel are not hind-leg vertices.
  if(!fore)influence*=smooth(-.99,-.85,z);
  influence*=1-smooth(.62,.92,y)*(1-smooth(.015,.19,Math.abs(x)));
  if(y>.80)influence*=fore?smooth(.07,.23,z):1-smooth(-.42,-.22,z);
  const lower=1-smooth(leg.joint[1]-.10,leg.joint[1]+.10,y),hoof=1-smooth(.105,.205,y);
  indices[ix]=0;weights[ix]=1-influence;
  if(hoof>0){indices[ix+1]=base+1;indices[ix+2]=base+2;weights[ix+1]=influence*(1-hoof);weights[ix+2]=influence*hoof}
  else{indices[ix+1]=base;indices[ix+2]=base+1;weights[ix+1]=influence*(1-lower);weights[ix+2]=influence*lower}
 }
 return {indices,weights,tail};
}
function deform(src,norm,bind,pose,out,on){
 const {indices,weights,tail}=bind,tr=pose.transforms;for(let i=0;i<src.length;i+=3){
  const x=src[i],y=src[i+1],z=src[i+2],nx=norm[i],ny=norm[i+1],nz=norm[i+2];let py=0,pz=0,sy=0,sz=0;
  for(let k=0;k<3;k++){const m=tr[indices[i+k]],w=weights[i+k];if(!w)continue;py+=w*(y*m.co-z*m.si+m.dy);pz+=w*(y*m.si+z*m.co+m.dz);sy+=w*(ny*m.co-nz*m.si);sz+=w*(ny*m.si+nz*m.co);}
  out[i]=x+tail[i/3]*pose.tail;out[i+1]=py;out[i+2]=pz;const l=Math.hypot(nx,sy,sz)||1;on[i]=nx/l;on[i+1]=sy/l;on[i+2]=sz/l;
 }
}
const api={cycle,speed,duty,stride,legs,foot,pose,bind,deform};if(typeof module!=='undefined')module.exports=api;else root.HorseMotion=api;
})(globalThis);
