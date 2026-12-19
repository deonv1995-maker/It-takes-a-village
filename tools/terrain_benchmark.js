// Woodland-specific terrain asset loader and deterministic rock placement.
// This is a benchmark module, not a game terrain/simulation API.
async function loadGroundMaterials(){
 const layers=GROUND.layers, texture=gl.createTexture();
 gl.activeTexture(gl.TEXTURE1);
 gl.bindTexture(gl.TEXTURE_2D_ARRAY,texture);
 // Four independent mipmapped 256x256 textures in one array: no atlas seam bleeding.
 gl.texStorage3D(gl.TEXTURE_2D_ARRAY,9,gl.RGBA8,256,256,layers.length);
 for(let i=0;i<layers.length;i++){
  const r=await fetch(layers[i].url);if(!r.ok)throw Error('Missing terrain surface '+layers[i].key);
  const bitmap=await decodeTexture(await r.arrayBuffer(),'image/jpeg');
  if(bitmap.width!==256||bitmap.height!==256)throw Error('Incorrect terrain texture size');
  gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,i,256,256,1,gl.RGBA,gl.UNSIGNED_BYTE,bitmap);
  if(bitmap.close)bitmap.close();
 }
 gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_WRAP_S,gl.REPEAT);
 gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_WRAP_T,gl.REPEAT);
 gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
 gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
 gl.activeTexture(gl.TEXTURE0);
 return texture;
}
function generateRocks(){
 const random=rnd(40691),all=[],types=Object.entries(GROUND.assets);
 // Prefer trail shoulders, then natural outcrops. Never obstruct trail core or spawn.
 for(let i=0;i<14000&&all.length<420;i++){
  let x,z;
  if(random()<.59){z=(random()-.5)*108;x=pathX(z)+(random()<.5?-1:1)*(2.05+Math.pow(random(),1.35)*9.5)}
  else{x=(random()-.5)*110;z=(random()-.5)*110}
  if(Math.abs(x)>55||Math.abs(z)>55||Math.hypot(x-pathX(32),z-32)<3)continue;
  const edge=Math.abs(x-pathX(z));if(edge<2.05||villageAvoid(x,z,1.2))continue;
  const slope=Math.hypot(height(x+.5,z)-height(x-.5,z),height(x,z+.5)-height(x,z-.5));
  const field=.5+.5*Math.sin(x*.23+Math.sin(z*.15))*Math.cos(z*.18);
  const nearTree=trees.some(t=>Math.hypot(t.x-x,t.z-z)<5.2);
  let options=types.map(([species,a])=>[species,a,a.weight*(a.radius>0?.23+field*.6+slope*2:1.0)*(species==='moss-boulder'?(nearTree?1.8:.45):1)]);
  let r=random()*options.reduce((sum,a)=>sum+a[2],0),choice=options.at(-1);
  for(const option of options){r-=option[2];if(r<=0){choice=option;break}}
  let [species,a]=choice,scale=a.scale[0]+random()*(a.scale[1]-a.scale[0]);
  let clearance=Math.max(.28,a.size[0]*scale*.56),radius=a.radius*scale;
  if(edge<1.9+clearance||trees.some(t=>Math.hypot(t.x-x,t.z-z)<DATA[t.species].radius*t.scale+clearance+.12))continue;
  if(all.some(t=>Math.hypot(t.x-x,t.z-z)<(clearance+t.clearance)*.70))continue;
  all.push({x,z,y:surfaceHeight(x,z)-Math.min(.08,a.size[1]*scale*.07),species,scale,angle:random()*TAU,clearance,radius});
 }
 return all;
}
