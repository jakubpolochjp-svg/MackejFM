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
