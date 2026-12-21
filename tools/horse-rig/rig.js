// Horse rig review · Alpha 11F.11b. Metres; +Y up, +Z forward.
// Rest landmarks fitted to existing approved horse mesh. Surface motion is
// dual-quaternion skinning with anatomical region weights, not muscle physics.
(function(root){'use strict';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
const bones=[],ids={};
function add(name,parent,a,b,group){const id=bones.length;ids[name]=id;bones.push({name,parent:parent==null?-1:ids[parent],a,b,group});return name;}
const C=(y,z)=>[0,y,z]; 
add('Pelvis',null,C(1.33,-.65),C(1.32,-.37),'body');
add('Lumbar','Pelvis',C(1.32,-.37),C(1.32,-.06),'body');
add('Thorax','Lumbar',C(1.32,-.06),C(1.37,.23),'body');
const neckPts=[[1.04,.35],[1.19,.40],[1.37,.45],[1.49,.51],[1.60,.57],[1.71,.64],[1.81,.71],[1.88,.77]];
let parent='Thorax';const neck=[];
for(let i=0;i<7;i++){let name='C'+(7-i);neck.push(name);parent=add(name,parent,C(...neckPts[i]),C(...neckPts[i+1]),'neck')}
add('Skull',parent,C(1.88,.77),C(1.60,1.075),'head');
add('Jaw','Skull',C(1.72,.76),C(1.55,1.045),'head');
const limbs=[];
for(const side of ['L','R']){
 const sign=side==='L'?-1:1,x=sign*.155;
 for(const front of [true,false]){
  const s=front?side+'_fore_':side+'_hind_',p=front?[[1.43,.11],[1.15,.44],[.81,.34],[.52,.313],[.135,.342],[.025,.405]]:[[1.29,-.68],[.94,-.56],[.50,-.77],[.135,-.715],[.025,-.65]];
  const labels=front?['Scapula','Humerus','Radius','Cannon','Pastern']:['Femur','Tibia','Cannon','Pastern'];
  const list=[];let par=front?'Thorax':'Pelvis';
  for(let i=0;i<labels.length;i++){const name=s+labels[i];list.push(name);par=add(name,par,[front?x:sign*.18,...p[i]],[front?x:sign*.18,...p[i+1]],front?'fore':'hind')}
  // Hoof is a rigid distal bone, separate from the flexible pastern.
  list.push(add(s+'Hoof',par,[front?x:sign*.18,...p[p.length-1]],[front?x:sign*.18,.012,front?.46:-.59],front?'fore':'hind'));
  limbs.push({side,front,names:list});
 }
}
const tailPts=[[1.34,-.85],[1.11,-.99],[.77,-1.035],[.29,-1.04]];parent='Pelvis';let tails=[];
for(let i=0;i<3;i++){let n='Tail'+(i+1);tails.push(n);parent=add(n,parent,C(...tailPts[i]),C(...tailPts[i+1]),'tail')}
function rot(a,x,y,z){const c=Math.cos(a),s=Math.sin(a);return [x,y*c-z*s,y*s+z*c]}
function transform(p,m){const [x,y,z]=rot(m.angle,...p);return [x+m.x,y+m.y,z+m.z]}
function pose(name='rest',amount=1){
 const a=clamp(amount),angles=Object.create(null);
 if(name==='fore'){// scapular rotation, shoulder swing, elbow, carpal flex, fetlock
  const swing=smooth(0,.72,a),fold=smooth(.13,1,a);Object.assign(angles,{L_fore_Scapula:-.08*swing,L_fore_Humerus:-.38*swing,L_fore_Radius:-.22*swing,L_fore_Cannon:1.60*fold,L_fore_Pastern:.12*fold,L_fore_Hoof:.06*fold});
 }else if(name==='hind'){
  Object.assign(angles,{L_hind_Femur:-.25*a,L_hind_Tibia:.74*a,L_hind_Cannon:-.94*a,L_hind_Pastern:.13*a});
 }else if(name==='graze'||name==='drink'){
  // Bend the seven cervical joints along a descending arc. Compute target
  // tangent per segment and solve local deviations; retain all bone lengths.
  const start=name==='graze'?1.86:1.69,end=name==='graze'?2.70:2.52;
  let prev=0;for(let i=0;i<7;i++){
   const [y,z]=neckPts[i], [yy,zz]=neckPts[i+1],rest=Math.atan2(zz-z,yy-y);
   const target=start+(end-start)*(i/6),global=(target-rest)*a;
   angles[neck[i]]=global-prev;prev=global;
  }angles.Skull=(name==='graze'?.79:.64)*a-prev;
 }else if(name==='jaw')angles.Jaw=.12*a;
 const matrices=[],joints=[];
 for(const bone of bones){const par=bone.parent<0?{angle:0,x:0,y:0,z:0}:matrices[bone.parent],p=transform(bone.a,par),angle=par.angle+(angles[bone.name]||0),q=rot(angle,...bone.a);
  const m={angle,x:p[0]-q[0],y:p[1]-q[1],z:p[2]-q[2]};matrices.push(m);joints.push({a:p,b:transform(bone.b,m),group:bone.group,name:bone.name});
 }
 return {matrices,joints};
}
function distribute(weights,names,y){
 // Blend between segment midpoints instead of anchoring a muscle to a single
 // pivot. Bone order is descending or ascending in Y, including hoof.
 const centers=names.map(n=>{const b=bones[ids[n]];return (b.a[1]+b.b[1])/2;});
 let t=y;if(centers[0]>centers.at(-1)){centers.forEach((v,i)=>centers[i]=-v);t=-t;}
 if(t<=centers[0]){weights[ids[names[0]]]=1;return}
 if(t>=centers.at(-1)){weights[ids[names.at(-1)]]=1;return}
 for(let i=0;i<centers.length-1;i++)if(t<=centers[i+1]){const w=smooth(centers[i],centers[i+1],t);weights[ids[names[i]]]=1-w;weights[ids[names[i+1]]]=w;return}
}
function bind(positions){
 const n=positions.length/3,count=6,indices=new Uint8Array(n*count),weights=new Float32Array(n*count);
 for(let i=0;i<n;i++){
  const [x,y,z]=positions.subarray(i*3,i*3+3),w=new Float64Array(bones.length),temp=new Float64Array(bones.length);
  const front=z>0,limb=limbs.find(l=>l.side===(x<0?'L':'R')&&l.front===front);
  let tail=(1-smooth(-1.01,-.84,z))*(1-smooth(.075,.18,Math.abs(x)))*(1-smooth(1.18,1.36,y));
  let leg=(1-smooth(front?.76:.77,front?1.37:1.30,y))*(smooth(.015,.075,Math.abs(x))*(1-smooth(.55,.85,y))+smooth(.025,.17,Math.abs(x))*smooth(.55,.85,y))*(front?smooth(.05,.26,z):1-smooth(-.42,-.25,z))*(1-tail);

  let head=smooth(.64,.88,z+.22*(y-1.77))*smooth(1.41,1.73,y);
  head=Math.max(head,smooth(.79,.99,z)*smooth(1.43,1.55,y));
  let cervical=smooth(-.09,.73,(y-1.12)*.85+(z-.37)*.50)*smooth(-.48,.54,z);
  let nh=Math.max(head,cervical)*(1-tail-leg),remaining=1-tail-leg-nh;
  if(leg>0){distribute(temp,limb.names,y);for(let k=0;k<w.length;k++)w[k]+=temp[k]*leg;temp.fill(0)}
  if(tail>0){distribute(temp,tails,y);for(let k=0;k<w.length;k++)w[k]+=temp[k]*tail;temp.fill(0)}
  if(nh>0){
   const h=clamp(head/Math.max(head,cervical,.001)),jaw=smooth(.76,1.03,z)*(1-smooth(1.56,1.67,y))*.92;
   distribute(temp,neck,1.13+((y-1.13)*.85+(z-.37)*.50)*.90);for(let k=0;k<w.length;k++)w[k]+=temp[k]*nh*(1-h);
   w[ids.Skull]+=nh*h*(1-jaw);w[ids.Jaw]+=nh*h*jaw;
  }
  const chest=smooth(-.20,.19,z),pelvis=1-smooth(-.65,-.28,z);
  w[ids.Thorax]+=remaining*chest;w[ids.Pelvis]+=remaining*(1-chest)*pelvis;w[ids.Lumbar]+=remaining*(1-chest)*(1-pelvis);
  const sorted=Array.from(w,(v,k)=>({v,k})).filter(q=>q.v>1e-6).sort((a,b)=>b.v-a.v).slice(0,count);
  const sum=sorted.reduce((s,v)=>s+v.v,0);for(let k=0;k<sorted.length;k++){indices[i*count+k]=sorted[k].k;weights[i*count+k]=sorted[k].v/sum}
 }
 return {indices,weights,count};
}
function deform(src,norm,binding,p,out,on){
 const dq=p.matrices.map(m=>{const c=Math.cos(m.angle/2),s=Math.sin(m.angle/2);return [c,s,.5*(m.y*c+m.z*s),.5*(m.z*c-m.y*s)]});
 const {indices,weights,count}=binding;
 for(let i=0;i<src.length/3;i++){
  let c=0,s=0,dy=0,dz=0;const ref=dq[indices[i*count]];
  for(let k=0;k<count;k++){let w=weights[i*count+k];if(!w)continue;const q=dq[indices[i*count+k]];if(q[0]*ref[0]+q[1]*ref[1]<0)w=-w;c+=q[0]*w;s+=q[1]*w;dy+=q[2]*w;dz+=q[3]*w;}
  const l=Math.hypot(c,s)||1;c/=l;s/=l;dy/=l;dz/=l;const C=c*c-s*s,S=2*c*s,ty=2*(dy*c-dz*s),tz=2*(dz*c+dy*s),k=i*3;
  out[k]=src[k];out[k+1]=src[k+1]*C-src[k+2]*S+ty;out[k+2]=src[k+1]*S+src[k+2]*C+tz;
  on[k]=norm[k];on[k+1]=norm[k+1]*C-norm[k+2]*S;on[k+2]=norm[k+1]*S+norm[k+2]*C;
 }
}
const api={bones,ids,limbs,neck,pose,bind,deform};if(typeof module==='object')module.exports=api;else root.HorseRig=api;
})(globalThis);
