const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8');
const ctx={console,atob,window:{}};vm.createContext(ctx);
const start=html.indexOf('const t="160"'),end=html.indexOf('\n{\nconst $ =',start);
vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);
const T=ctx.window.THREE,rt=require('../fm-data/square-block-runtime.js');
function model(){
  function geo(){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.BufferAttribute(new Float32Array(99),3));
    g.setIndex(Array.from({length:33},(_,i)=>i));
    for(let i=0;i<11;i++)g.addGroup(i*3,3,i);
    return g;
  }
  return {geometry:geo(),fmSquareLOD:{far:geo()},material:Array.from({length:11},(_,i)=>new T.MeshLambertMaterial({map:i?new T.Texture():null}))};
}
const m=model(),maps=m.material.map(a=>a.map);
rt.batchFacades(T,m);
for(const g of [m.geometry,m.fmSquareLOD.far]){
  assert.equal(g.groups.length,3);
  assert.equal(g.groups.reduce((s,q)=>s+q.count,0),33);
  for(const q of g.groups.slice(1)){
    const mat=m.material[q.materialIndex],shader={uniforms:{},vertexShader:'#include <uv_vertex>',fragmentShader:'#include <map_fragment>'};
    mat.onBeforeCompile(shader);
    assert(shader.vertexShader.includes('vFmSlot=fmSlot')&&shader.fragmentShader.includes('textureGrad'));
    for(let k=q.start;k<q.start+q.count;k++){
      const slot=g.attributes.fmSlot.getX(g.index.getX(k));
      assert.equal(slot?shader.uniforms['fmMap'+slot].value:mat.map,maps[Math.floor(k/3)]);
    }
  }
}
for(const mode of ['shared','transparent','alpha']){
  const b=model();
  if(mode==='shared')b.fmSquareLOD.far.index.array[5]=0;
  if(mode==='transparent')b.material[5].transparent=true;
  if(mode==='alpha')b.material[3].alphaTest=.5;
  rt.batchFacades(T,b);
  assert.equal(b.geometry.groups.length,11);
  assert.equal(b.material.length,11);
}
