const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync('Frydek-Mistek.html','utf8');
const probes=require('../dev/grade-probes.json');
const ctx={groundMesh:(x,z)=>40+(x-1100)*.05-(z-1100)*.12};
const start=h.indexOf('const OLD_TOWN_OPENINGS='),end=h.indexOf('let FM_SQUARE_BLOCK=',start);
assert(start>0&&end>start);
vm.runInNewContext(h.slice(start,end)+'\nthis.anchors=OLD_TOWN_OPENINGS;this.skirts=OLD_TOWN_SKIRTS;',ctx);
assert.equal(Object.keys(probes).length,106);
assert.equal(Object.values(probes).filter(([n])=>n.startsWith('Zámecké nám.')).length,31);
assert.equal(ctx.oldTownDatum('unlisted',12),12);
assert.equal(ctx.oldTownDatum('BU.29274925',12),12);
for(const [id,[x,z,y]] of Object.entries(ctx.anchors)){
  assert(probes[id],id);
  const target=ctx.groundMesh(x,z)-y+.065;
  assert(Math.abs(ctx.oldTownDatum(id,target-2)-target)<1e-6);
  assert.equal(ctx.oldTownDatum(id,target+.3),target+.3);
}
const rt=require('../fm-data/square-block-runtime.js'),realm={window:{},console,atob};
const a=h.indexOf('const t="160"'),b=h.indexOf('\n{\nconst $ =',a);
vm.runInNewContext('{'+h.slice(a,b)+'\nwindow.THREE=THREE;}',realm);
const T=realm.window.THREE;
let checked=0;
for(const file of fs.readdirSync('fm-data').filter(f=>/^square-block-\d+\.js$/.test(f))){
 for(const m of JSON.parse(fs.readFileSync('fm-data/'+file,'utf8').replace(/^[^=]+=/,'').trim().slice(0,-1))){
  if(!ctx.skirts[m.id]&&m.id!=='BU.29274925')continue;
  const [size,edge]=ctx.skirts[m.id]||[m.vertices,[]],indices=new Set(edge);
  assert.equal(size,m.vertices);
  assert.equal(indices.size,edge.length);
  assert(edge.every(i=>i>=0&&i<size));
  const g=rt.geometry(T,m),p=g.attributes.position,before=p.array.slice();
  const y=ctx.groundMesh(m.x,m.z)+3;
  ctx.oldTownFoundation(m,g,y);
  for(let i=0;i<p.count;i++){
    const prev=before[i*3+1];
    if(m.id==='BU.29274925'){
      if(Math.hypot(m.x+p.getX(i)-1045.6,m.z+p.getZ(i)-1052.1)<8)assert.equal(p.getY(i),prev);
    }else if(indices.has(i)){
      assert(y+p.getY(i)<ctx.groundMesh(m.x+p.getX(i),m.z+p.getZ(i))-.24);
    }else assert.equal(p.getY(i),prev);
  }
  if(m.id==='BU.29274925')assert(p.getY(probes[m.id][1])>.2);
  checked++;
 }
}
assert.equal(checked,7);
