const assert=require('node:assert/strict');
const rt=require('../fm-data/city-stream-runtime.js');
(async()=>{
 const cat={targets:[{id:'A',fallbackIds:['B','C'],legacyOverlayIds:['B']}],cells:[{name:'a',ids:['A'],x:0,z:0}]};
 const geo=()=>({dispose(){}}),mesh=()=>({geometry:geo(),fmSquareLOD:{near:geo(),far:geo()},material:{dispose(){}}});
 let failed=false,attach=0,detach=0;
 const api=rt.create(cat,{testMode:true,read:async()=>({models:[{id:'A'}],lod:{A:{}}}),prepare:async()=>new Map(failed?[]:[['A',mesh()]]),attach(){attach++},detach(){detach++}});
 const objects=['A','B','C'].map(id=>[id,{userData:{},visible:true}]);for(const [id,m] of objects)assert(api.registerFallback(id,m));
 assert.deepEqual(api.mapIdsFor('B'),['A','B','C']);assert.equal(api.targets.size,3);assert.equal(api.primaryTargets.size,1);
 assert.equal(await api.forceLoad('a'),true);for(const [id,m] of objects){assert(api.isActive(id));assert(!m.visible)}
 const late={userData:{},visible:true};assert(api.registerFallback('B',late));assert(!late.visible);
 assert.equal(api.active.size,1);assert.equal(attach,1);
 api.forceUnload('a');for(const [id,m] of objects){assert(!api.isActive(id));assert(m.visible)}
 assert(late.visible);assert.equal(detach,1);
 failed=true;assert.equal(await api.forceLoad('a'),false);assert.equal(api.active.size,0);assert(objects.every(([,m])=>m.visible));
 assert.throws(()=>rt.create({targets:[{id:'A',fallbackIds:['B']},{id:'B'}],cells:[{name:'a',ids:['A','B']}]},{enabled:false}),/Overlapping/);
 assert.throws(()=>rt.create({targets:[{id:'A',fallbackIds:['B','B']}],cells:[{name:'a',ids:['A']}]},{enabled:false}),/Invalid/);
 console.log('PASS composite primary ownership, aliases, late fallback, rollback, duplicate map IDs');
})().catch(err=>{console.error(err);process.exitCode=1;});
