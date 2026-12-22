const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(require('node:path').join(__dirname,'../Frydek-Mistek.html'),'utf8');
const quality = html.substring(html.indexOf('const cityLook='),html.indexOf('const fmQ=startupQuality();'));
function startup(hash='',saved=null){
  return vm.runInNewContext(quality+'startupQuality()',{
    location:{hash,href:'http://localhost/'+hash},
    localStorage:{getItem(){if(saved==='blocked')throw Error();return saved}}
  });
}
assert.equal(startup(),1);
assert.equal(startup('#city=0'),0);
assert.equal(startup('', '0'),0);
assert.equal(startup('#city=0&q=2','0'),2);
assert.equal(startup('#q=0','2'),0);
assert.equal(startup('', 'blocked'),1);
assert.equal(startup('', ''),1);
const {selectLOD}=require('../fm-data/square-block-runtime.js');
for(const [q,enter,exit] of [[0,75,58],[1,100,80],[2,160,135]]){
  const mesh={fmSquareLOD:{near:{},far:{},active:false}};
  assert.equal(selectLOD(mesh,(enter+1)**2,q),true);
  assert.equal(selectLOD(mesh,(enter-1)**2,q),true);
  assert.equal(selectLOD(mesh,exit**2,q),false);
  assert.equal(mesh.geometry,mesh.fmSquareLOD.near);
}
// Both sky shaders must remain at the far depth, even when the draw range
// is shorter than the physical 820 m dome.
assert.equal(html.split('dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w;').length-1,2);
