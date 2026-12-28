const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(require.resolve('../Frydek-Mistek.html'), 'utf8');
const rt = require('../fm-data/square-block-runtime.js');
const window = {FM_DATA:{}, FMSquareBlock:rt};
const ctx = vm.createContext({window, console, atob});
const start = html.indexOf('const t="160"');
const end = html.indexOf('\n{\nconst $ =', start);
vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);
for (const name of ['zamecka','zamecka-lod']) {
  vm.runInContext(fs.readFileSync(require.resolve('../fm-data/'+name+'.js'),'utf8'),ctx);
}
const T = window.THREE;
const active = new Map(), location = {hash:''};
const register = new Function('window','THREE','location','FM_ZAMECKA_ACTIVE',
  html.slice(html.indexOf('function registerZamecka('),html.indexOf('function rivieraBuild('))+
  'return registerZamecka;')(window,T,location,active);
for(const model of window.FM_DATA.zamecka.models){
  const near = new T.BufferGeometry();
  near.setAttribute('position',new T.BufferAttribute(rt.decode(model.p,Float32Array),3));
  near.setAttribute('lowRise',new T.BufferAttribute(new Uint8Array(near.attributes.position.count),1));
  near.setIndex(new T.BufferAttribute(rt.decode(model.i,Uint32Array),1));
  near.computeBoundingSphere();
  for(const hash of ['#squarelod=0','#squareblock=8','#squareblock=0']){
    location.hash=hash;
    const fallback = new T.Mesh(near);
    register(fallback,model);
    assert.equal(fallback.fmSquareLOD,undefined);
    assert.equal(fallback.geometry,near);
  }
  location.hash='#squareblock=9';
  const mesh = new T.Mesh(near);
  register(mesh,model);
  for(const [q,inner,outer] of [[0,42,55],[1,60,78],[2,95,120]]){
    assert(!rt.selectLOD(mesh,outer**2,q));
    assert(rt.selectLOD(mesh,(outer+1)**2,q));
    assert(mesh.geometry.index.count<near.index.count);
    assert.equal(mesh.geometry.attributes.lowRise,near.attributes.lowRise);
    assert.equal(mesh.geometry.attributes.position,near.attributes.position);
    assert(rt.selectLOD(mesh,(inner+1)**2,q));
    assert(!rt.selectLOD(mesh,inner**2,q));
    assert.equal(mesh.geometry,near);
  }
}
assert.deepEqual([...active.keys()].sort(),Array.from(window.FM_DATA.zamecka.removeWorld).sort());
