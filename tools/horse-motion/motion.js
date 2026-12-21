// Alpha 11F.11 — isolated equine gait evaluator, metres, glTF +Y up/+Z forward.
// The approved static mesh and gameplay remain untouched. No DOM dependencies.
(function(root){
'use strict';
const TAU=2*Math.PI,clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),smooth=(a,b,v)=>{const t=clamp((v-a)/(b-a));return t*t*(3-2*t)};
// Original authored gait definitions: the reference GIFs informed timing and
// posture, not copied animation data. Units are metres and seconds.
const gaits={
 walk:{cycle:1.18,speed:.76,duty:.66,lift:.115,offset:[0,.75,.5,.25],roll:.23,bob:.012,pitch:.014},
 trot:{cycle:.78,speed:1.42,duty:.44,lift:.205,offset:[0,.5,.5,0],roll:.29,bob:.037,pitch:.021},
 canter:{cycle:.84,speed:2.45,duty:.39,lift:.25,offset:[0,.66,.83,.83],roll:.34,bob:.055,pitch:.075},
 gallop:{cycle:.69,speed:3.55,duty:.31,lift:.33,offset:[0,.56,.88,.72],roll:.39,bob:.068,pitch:.12}
};
for(const g of Object.values(gaits)){g.stride=g.cycle*g.speed;g.half=g.stride*g.duty/2;}
const {cycle,speed,duty,stride}=gaits.walk;
const rearDuration=2.8, actions={rear:rearDuration,graze:5.4,drink:4.8,stand:5};
const gaitOf=mode=>typeof mode==='object'?mode:gaits[mode];
const mix=(a,b,w)=>a+(b-a)*w;
// Interpolate cadence, stride and cyclic footfall offsets instead of returning
// to a standing pose between moving gaits.
function mixGait(a,b,w){
 a=gaitOf(a);b=gaitOf(b);w=clamp(w);
 const g={};for(const key of ['cycle','speed','duty','lift','roll','bob','pitch'])g[key]=mix(a[key],b[key],w);
 g.offset=a.offset.map((x,i)=>x+((((b.offset[i]-x+.5)%1+1)%1)-.5)*w);
 g.stride=g.cycle*g.speed;g.half=g.stride*g.duty/2;return g;
}
const legs=[
 {name:'Left hind',side:-1,front:false,offset:0,hip:[-.18,.98,-.65],joint:[-.18,.49,-.775],ankle:[-.18,.135,-.715]},
 {name:'Left fore',side:-1,front:true,offset:.75,hip:[-.15,.95,.35],joint:[-.15,.52,.313],ankle:[-.15,.135,.342]},
 {name:'Right hind',side:1,front:false,offset:.5,hip:[.18,.98,-.65],joint:[.18,.49,-.775],ankle:[.18,.135,-.715]},
 {name:'Right fore',side:1,front:true,offset:.25,hip:[.15,.95,.35],joint:[.15,.52,.313],ankle:[.15,.135,.342]}
];
function foot(phase,mode='walk'){
 const g=gaitOf(mode),p=((phase%1)+1)%1;
 if(p<g.duty){
  const u=p/g.duty;
  // Heel settles, flat midstance, then toe rolls away. Forward travel
  // exactly cancels local contact-anchor motion while this foot is planted.
  const roll=-g.roll*.36*(1-smooth(0,.20,u))+g.roll*smooth(.72,1,u);
  return {z:g.half-g.stride*p,y:0,roll,stance:true};
 }
 const u=(p-g.duty)/(1-g.duty),w=3*u*u-2*u*u*u;
 const z=-g.half+2*g.half*w-g.stride*(1-g.duty)*u*(1-u)*(1-2*u);
 const roll=g.roll*(1-u)-g.roll*.36*u+.12*Math.sin(Math.PI*u);
 return {z,y:g.lift*Math.sin(Math.PI*u)**1.5,roll,stance:false};
}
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
const rotation=(y,z,theta,ty=0,tz=0)=>{const co=Math.cos(theta),si=Math.sin(theta);return {co,si,dy:y-y*co+z*si+ty,dz:z-y*si-z*co+tz}};
const point=(p,m)=>[p[0],p[1]*m.co-p[2]*m.si+m.dy,p[1]*m.si+p[2]*m.co+m.dz];
const vector=(p,q,a)=>{let co=Math.cos(a),si=Math.sin(a),y=q[1]-p[1],z=q[2]-p[2];return [p[0],y*co-z*si,y*si+z*co]};
const sum=(a,b)=>a.map((x,i)=>x+b[i]);
function hoofTarget(leg,f,w){
 // contact point depends on roll sign; the forward toe or rear heel
 // touches the ground. Hoof and ankle move as a rigid unit.
 const a=leg.ankle,roll=f.roll*w,edge=roll>=0?(leg.front?.463:-.592):(leg.front?.309:-.749),pivot=[a[0],.002,edge];
 const m=rotation(pivot[1],pivot[2],roll,f.y*w,f.z*w);
 return {matrix:m,ankle:point(a,m),contact:point(pivot,m),roll};
}
function pose(t,mode='walk',blend=mode==='stand'?0:1){
 const w=clamp(blend),g=gaitOf(mode),phase=g?t/g.cycle:0;
 const rear=mode==='rear'?((t%rearDuration)+rearDuration)%rearDuration/rearDuration:0;
 const rise=mode==='rear'?smooth(.13,.39,rear)*(1-smooth(.57,.85,rear))*w:0;
 const crouch=mode==='rear'?(smooth(0,.11,rear)*(1-smooth(.11,.22,rear))+.55*smooth(.70,.82,rear)*(1-smooth(.82,.94,rear)))*w:0;
 const feeding=mode==='graze'||mode==='drink';
 const feedPhase=feeding?((t%actions[mode])+actions[mode])%actions[mode]/actions[mode]:0;
 const lower=feeding?smooth(0,.26,feedPhase)*(1-smooth(.78,1,feedPhase))*w:0;
 const pitch=g?g.pitch*Math.sin(TAU*phase)*w:-.65*rise;

 let bob=g?(-.022+g.bob*Math.cos(TAU*phase*(g.duty<.40?1:2)))*w:-.085*crouch-.025*lower;
 const pivot=g?[1.05,-.15]:[.98,-.65],shift=-.10*rise;
 // Compute contacts and body offsets before both IK links. Limit root height
 // by all active targets so neither pair teleports or stretches to reach.
 const goals=legs.map((leg,i)=>{
   const f=g?foot(phase+g.offset[i],mode):{y:0,z:0,roll:0,stance:true};
   const roll=hoofTarget(leg,f,w),a=leg.hip,b=leg.joint,c=leg.ankle;
   const body=rotation(...pivot,pitch,0,shift),hip=point(a,body);
   // The shoulder and pelvis each advance slightly with their own limb phase.
   if(g){hip[2]+=(g.speed>2?.035:.023)*w*Math.sin(TAU*(phase+g.offset[i]));hip[1]+=.007*w*Math.cos(TAU*(phase+g.offset[i]));}
   if(!(rise>.005&&leg.front)){
     const max=len(a,b)+len(b,c)-.001, dz=roll.ankle[2]-hip[2]; 
     bob=Math.min(bob,roll.ankle[1]+Math.sqrt(Math.max(0,max*max-dz*dz))-hip[1]);
   }
   return {leg,f,roll,hip};
 });
 const body=rotation(...pivot,pitch,bob,shift),out=[body],feet=[];
 for(const {leg,f,roll,hip} of goals){
  const a=leg.hip,b=leg.joint,c=leg.ankle,H=[hip[0],hip[1]+bob,hip[2]];
  let J,K,clipping,hm;
  if(mode==='rear'&&leg.front){
   // Separate action: fold the forelimbs as the trunk rises while the
   // hind hooves remain in their original support positions.
   const upper=pitch-.52*rise,lower=pitch+1.20*rise;
   J=sum(H,vector(a,b,upper));K=sum(J,vector(b,c,lower));
   const fk=1-smooth(0,.24,rise);
   const [j,k]=ik(H,roll.ankle,len(a,b),len(b,c));
   J=J.map((x,i)=>x*(1-fk)+j[i]*fk);K=K.map((x,i)=>x*(1-fk)+k[i]*fk);
   hm=rotation(c[1],c[2],.6*rise,K[1]-c[1],K[2]-c[2]);clipping=0;
  }else{
   [J,K,clipping]=ik(H,roll.ankle,len(a,b),len(b,c));
   if(w<1){J=J.map((v,i)=>v*w+b[i]*(1-w));K=K.map((v,i)=>v*w+c[i]*(1-w));}
   hm={...roll.matrix,dy:roll.matrix.dy+K[1]-roll.ankle[1],dz:roll.matrix.dz+K[2]-roll.ankle[2]};
  }
  out.push(segment(a,b,H,J),segment(b,c,J,K),hm);
  feet.push({name:leg.name,stance:f.stance&&!(leg.front&&rise>.03),offset:K[2]-c[2],lift:K[1]-c[1],contact:roll.contact,clipping:Math.abs(clipping)});
 }
 const angle=.025*Math.sin(t*1.7)+(g?(g.speed>1?.035:.055)*Math.sin(TAU*phase):.12*rise)*w;
 const neck=[0,1.32,.43],n=point(neck,body);
 let head=rotation(neck[1],neck[2],angle+pitch,n[1]-neck[1],n[2]-neck[2]), neckMatrix=body;
 if(feeding){
  const a=lower*((mode==='drink'?1.38:1.55)+(mode==='drink'?.025:.045)*Math.sin(t*(mode==='drink'?6:3.7)));
  const pivot=[.88,.36],p=point([0,...pivot],body);
  neckMatrix=rotation(...pivot,a+pitch,p[1]-pivot[0],p[2]-pivot[1]);
  const poll=[0,1.84,.74],headPivot=point(poll,neckMatrix);
  head=rotation(poll[1],poll[2],a+pitch-.58*lower,headPivot[1]-poll[1],headPivot[2]-poll[2]);
 }
 out.push(head,neckMatrix);
 return {transforms:out,feet,bob,tail:.05*Math.sin(t*2.4)+.02*Math.sin(t*5.3)};
}
// Rest-space weights authored around the actual horse landmarks. All four legs
// are independent; distal vertices never mix with the opposite limb.
function bind(positions){
 const n=positions.length/3,indices=new Uint8Array(n*3),weights=new Float32Array(n*3),tail=new Float32Array(n),neckWeights=new Float32Array(n);
 for(let i=0;i<n;i++){
  const x=positions[i*3],y=positions[i*3+1],z=positions[i*3+2],ix=i*3;
  const head=smooth(.40,.69,z)*smooth(1.27,1.63,y);
  neckWeights[i]=smooth(.01,.75,.72*(y-.97)+.69*(z-.22));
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
 return {indices,weights,tail,neckWeights};
}
function deform(src,norm,bind,pose,out,on){
 const {indices,weights,tail,neckWeights}=bind,tr=pose.transforms;for(let i=0;i<src.length;i+=3){
  const x=src[i],y=src[i+1],z=src[i+2],nx=norm[i],ny=norm[i+1],nz=norm[i+2];let py=0,pz=0,sy=0,sz=0;
  for(let k=0;k<3;k++){const index=indices[i+k],m=tr[index],weight=weights[i+k];if(!weight)continue;
   // Only torso-influenced neck vertices are additionally flexed in feeding.
   let w=weight;if(index===0&&tr[14]!==tr[0]){const q=tr[14],v=weight*neckWeights[i/3];w-=v;py+=v*(y*q.co-z*q.si+q.dy);pz+=v*(y*q.si+z*q.co+q.dz);sy+=v*(ny*q.co-nz*q.si);sz+=v*(ny*q.si+nz*q.co);}
   py+=w*(y*m.co-z*m.si+m.dy);pz+=w*(y*m.si+z*m.co+m.dz);sy+=w*(ny*m.co-nz*m.si);sz+=w*(ny*m.si+nz*m.co);}
  out[i]=x+tail[i/3]*pose.tail;out[i+1]=py;out[i+2]=pz;const l=Math.hypot(nx,sy,sz)||1;on[i]=nx/l;on[i+1]=sy/l;on[i+2]=sz/l;
 }
}
const api={gaits,actions,mixGait,rearDuration,cycle,speed,duty,stride,legs,foot,pose,bind,deform};if(typeof module!=='undefined')module.exports=api;else root.HorseMotion=api;
})(globalThis);
