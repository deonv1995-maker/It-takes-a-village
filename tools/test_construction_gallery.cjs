const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const dist = path.resolve(process.argv[2] || 'dist');
const dir = path.join(dist,'construction-gallery');
const html = fs.readFileSync(path.join(dir,'index.html'),'utf8');
const dataHTML = html.match(/<script id="construction-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const data = JSON.parse(dataHTML);
const manifest = JSON.parse(fs.readFileSync(path.resolve(__dirname,'../art/construction/manifest.json'),'utf8'));
const ids = ['construction-data','building','stage','stage-image','stage-name','stage-desc','triangles','stage-download','yard-link','prev','next'];
const nodes = Object.fromEntries(ids.map(id => [id,{value:'',events:{},attrs:{},addEventListener(event,cb){this.events[event]=cb},setAttribute(key,value){this.attrs[key]=value}}]));
nodes['construction-data'].textContent=dataHTML;
nodes.building.value=Object.keys(data)[0]; nodes.stage.value='0';
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById(id){assert.ok(nodes[id],id);return nodes[id]}}});
assert.deepEqual(Object.keys(data),Object.keys(manifest.families));
let count=0;
for (const [key,family] of Object.entries(data)){
  assert.equal(family.stages.length,manifest.stageOrder.length);
  nodes.building.value=key; nodes.building.events.change();
  for (let i=0;i<family.stages.length;i++){
    nodes.stage.value=String(i); nodes.stage.events.input();
    const s=family.stages[i],model=manifest.assets[manifest.families[key].stages[i]];
    assert.equal(nodes['stage-name'].textContent,`${i+1} of ${family.stages.length} · ${s.name}`);
    assert.equal(nodes['stage-image'].src,s.image); assert.equal(nodes['stage-download'].href,s.model);
    assert.equal(nodes['stage-desc'].textContent,s.description); assert.equal(nodes['yard-link'].href,family.route);
    assert.equal(nodes.stage.attrs['aria-valuetext'],s.name);
    assert.equal(s.triangles,model.model.triangles);
    assert.equal(nodes.prev.disabled,i===0); assert.equal(nodes.next.disabled,i===family.stages.length-1);
    for(const url of [s.image,s.model,family.route+'index.html']) assert.ok(fs.statSync(path.resolve(dir,url)).isFile(),url);
    nodes.next.events.click(); assert.equal(Number(nodes.stage.value),Math.min(i+1,family.stages.length-1));
    nodes.stage.value=String(i); nodes.prev.events.click(); assert.equal(Number(nodes.stage.value),Math.max(0,i-1));
    count++;
  }
}
assert.equal(Number(html.match(/id="stage" type="range" min="0" max="(\d+)"/)[1]),manifest.stageOrder.length-1);
console.log(`PASS: construction inspector ${count} states, family changes, slider, buttons, preview and model links`);
