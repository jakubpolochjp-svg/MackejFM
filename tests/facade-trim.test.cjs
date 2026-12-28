const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('Frydek-Mistek.html','utf8');
const ctx={};
vm.runInNewContext(html.slice(html.indexOf('function facadeTrim('),html.indexOf('function t3Flush(')),ctx);
const box=(id,x,y,z)=>[id,[10,20,30,0,x,y,z]];
const parts=[
  box('bar',.07,1.3,.05),box('window',1,1.5,.04),
  box('band',1,.14,.08),box('base',14,.5,.1),
  box('plate',1,.8,.03),box('rail',.08,.08,1.9)
];
const lod=ctx.facadeTrim(parts);
assert.deepEqual(Array.from(lod.ordered,p=>p[0]),['window','base','plate','band','bar','rail']);
assert.equal(lod.ordered.length,parts.length);
assert.equal(lod.base,3);
assert.equal(lod.mid,4);
for(const [q,near] of [55,85,120].entries()){
  const move=(d,mode=false)=>lod.count=ctx.facadeCount(lod,d,q,mode);
  const far=near*1.65;
  assert.equal(move(0),6);
  assert.equal(move(near+9),6);
  assert.equal(move(near+11),4);
  assert.equal(move(near+1),4);
  assert.equal(move(far+13),3);
  assert.equal(move(far+1),3);
  assert.equal(move(far-1),4);
  assert.equal(move(near-1),6);
  assert.equal(move(400),3);
  assert.equal(move(400,true),6);
}
