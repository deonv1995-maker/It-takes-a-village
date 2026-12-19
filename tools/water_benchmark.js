// Optional riverside art-test layer. One low-cost opaque water draw, no reflection
// pass, no physics/swimming. Terrain and water derive from a shared scene descriptor.
const RIVER=SCENE.water||null;
function riverCenter(z){return RIVER.centerX+RIVER.meander*(Math.sin(z*.075)+.35*Math.sin(z*.19))}
function riverDistance(x,z){return RIVER?Math.abs(x-riverCenter(z)):Infinity}
function riverSmooth(a,b,x){let t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)}
function riverTerrain(x,z,base){
 if(!RIVER)return base;
 let d=riverDistance(x,z),outer=RIVER.halfWidth+RIVER.bankWidth,top=Math.max(base,RIVER.level+.7);
 if(d>outer+2.5)return base;
 if(d>outer)return top+(base-top)*riverSmooth(outer,outer+2.5,d);
 let bed=RIVER.level-RIVER.depth+.12*Math.sin(z*.16+x*.44);
 return bed+(top-bed)*riverSmooth(RIVER.halfWidth-1.8,outer,d);
}
function riverAvoid(x,z,pad=0){return !!RIVER&&riverDistance(x,z)<RIVER.halfWidth+2.2+pad}
function riverBlocked(x,z){
 if(!RIVER||riverDistance(x,z)>RIVER.halfWidth+RIVER.bankWidth)return false;
 let ground=surfaceHeight(x,z);
 if(ground>=RIVER.level+.06)return false;
 // Real dock floor zones supply a walkable path above the water.
 return villageFloor(x,z,-999)<RIVER.level+.12;
}
function makeRiver(){
 if(!RIVER)return null;
 let p=[],n=[],uv=[],c=[],idx=[],extent=RIVER.extent,steps=60,width=RIVER.halfWidth+RIVER.bankWidth;
 for(let i=0;i<=steps;i++){let z=-extent+2*extent*i/steps;for(let side of [-1,1]){p.push(riverCenter(z)+side*width,RIVER.level,z);n.push(0,1,0);uv.push(0,0);c.push(1,1,1)}if(i<steps){let a=i*2;idx.push(a,a+2,a+1,a+1,a+2,a+3)}}
 return primitive([new Float32Array(p),new Float32Array(n),new Float32Array(uv),new Float32Array(c),new Uint16Array(idx)],tex1(),0,null,true);
}
function drawRiver(mesh){
 if(!mesh)return 0;
 gl.uniform1f(U.uWater,1);gl.uniform1f(U.uGround,1);gl.bindTexture(gl.TEXTURE_2D,mesh.texture);gl.bindVertexArray(mesh.vao);gl.drawElements(gl.TRIANGLES,mesh.count,mesh.type,0);gl.uniform1f(U.uWater,0);return mesh.count/3;
}
