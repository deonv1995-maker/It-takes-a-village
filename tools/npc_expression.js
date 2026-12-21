// Continuous, deterministic character-specific upper-body acting layer.
// Pure functions: no render, physics, input, mutable random stream or timer.
// The base gait still owns foot planting, lower body, pace and clip phase.
(function(root){
'use strict';
const TAU=2*Math.PI,clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
function hash(x){x=Math.imul(x^(x>>>16),0x45d9f3b);x=Math.imul(x^(x>>>16),0x45d9f3b);return (x^(x>>>16))>>>0;}
function rand(seed,i){return hash(seed+Math.imul(i+1,0x9e3779b1))/4294967296;}
function style(key,index){
 let seed=(index+1)|0;for(let i=0;i<key.length;i++)seed=Math.imul(seed^key.charCodeAt(i),16777619);
 return {seed:hash(seed),tempo:.83+.27*rand(seed,0),offset:rand(seed,1)*TAU,
  lean:4.8+2.8*rand(seed,2),leftGain:.72+.56*rand(seed,3),rightGain:.72+.56*rand(seed,4),
  leftLag:-.46+.78*rand(seed,5),rightLag:-.46+.78*rand(seed,6),wrist:2.5+3.2*rand(seed,7)};
}
// Independent, finite gestures. Events are zero at both boundaries so a new
// event cannot pop into the pose. The actor seed makes timing reproducible.
function gesture(s,time){
 const slotLen=5.7,t=time+rand(s.seed,9)*slotLen,slot=Math.floor(t/slotLen),u=t-slot*slotLen;
 const seed=hash(s.seed^Math.imul(slot,0x27d4eb2d));
 const side=rand(seed,0)<.5?'L':'R';
 const start=.55+1.9*rand(seed,1),span=.85+1.1*rand(seed,2);
 const p=(u-start)/span,amp=p>0&&p<1&&rand(seed,3)>.15?Math.sin(Math.PI*p)**2*(.65+.35*rand(seed,4)):0;
 return {side,amp};
}
// Degrees about the local +X,+Y,+Z axes. The lean is added to the relaxed
// rest gait's -2.3° spine pitch; the resulting net pitch is modestly forward.
function sample(s,time,phase,weight,speedRatio=1,turnIntent=0){
 const w=clamp(weight,0,1),pace=clamp(speedRatio,0,1.20),p=TAU*phase;
 const turn=clamp(turnIntent,-1,1);
 const t=time*s.tempo+s.offset,g=gesture(s,time),a={};
 const drift=Math.sin(t*.82)+.38*Math.sin(t*1.43+1.7);
 const lean=w*(s.lean*(.70+.30*pace)+1.25*Math.cos(2*p-.45))+(1-w)*.45*Math.sin(t*.57);
 a.spine=[lean, .85*drift, w*.95*Math.sin(p+.55)+.45*Math.sin(t*.88)-turn*1.65];
 a.neck=[-lean*.52,.55*Math.sin(t*.64+.7),-.28*Math.sin(p+.55)*w];
 a.head=[-lean*.32+.6*Math.sin(t*.71),1.9*Math.sin(t*.47+1.2)+.7*Math.sin(t*1.12)+turn*7.5,.45*Math.sin(t*.68)];
 for(const side of ['L','R']){
  const sign=side==='L'?1:-1,shift=side==='L'?0:Math.PI,ph=p+shift;
  const lag=side==='L'?s.leftLag:s.rightLag,gain=side==='L'?s.leftGain:s.rightGain;
  const breathing=Math.sin(t*.93+shift)*.7+Math.sin(t*1.63+shift+.6)*.33;
  const active=g.side===side?g.amp:0;
  const arm=w*7.6*(gain*Math.cos(ph+.15+lag)-Math.cos(ph+.15));
  // Keep the shoulder adduction safe; let the elbows and wrists perform the
  // occasional adjustment rather than generating arbitrary wide arm flails.
  a['upperArm.'+side]=[arm+1.2*breathing-active*3.0,sign*(.8*breathing+active*2),sign*(.45*breathing+1.2*active)];
  a['forearm.'+side]=[w*2.4*Math.sin(ph-.4+lag)-active*(8.5+2.5*w)-1.2*breathing,sign*(.9*breathing+2.4*active),sign*(.8*active)];
  a['hand.'+side]=[s.wrist*(.60*Math.sin(t*1.21+shift)+.32*Math.sin(t*2.04+shift+.8))+w*2.2*Math.sin(ph-.7)-active*3.2,sign*(2.2*Math.sin(t*.89+shift)+active*6),sign*(1.35*Math.sin(t*1.12+shift)+active*2.3)];
 }
 return a;
}
const api={style,sample,gesture};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcExpression=api;
})(typeof globalThis!=='undefined'?globalThis:this);
