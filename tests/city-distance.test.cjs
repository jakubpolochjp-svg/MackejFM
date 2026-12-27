const assert=require('node:assert/strict');
const rt=require('../fm-data/city-stream-runtime.js');
const blocks=require('../fm-data/square-block-runtime.js');

assert.deepEqual([...blocks.decodeBytes('AAH+/w==')],[0,1,254,255]);
const material={map:{},onBeforeCompile(shader){shader.night=true;},customProgramCacheKey:()=> 'night'};
blocks.filterFacade(material);
blocks.filterFacade(material);
const shader={fragmentShader:'#include <map_fragment>'};
material.onBeforeCompile(shader);
assert.equal(shader.night,true);
assert.equal(material.customProgramCacheKey(),'night-city-mip-1');
assert(shader.fragmentShader.includes('smoothstep(24.,135.'));
for(const m of [{map:{},transparent:true},{map:{},alphaTest:.1},{}]){
  blocks.filterFacade(m);
  assert.equal(m.onBeforeCompile,undefined);
}

(async()=>{
  // Four central cells plus two competing for the fifth slot on Performance.
  const cells=[0,0,0,0,-80,80].map((x,i)=>({name:'c'+i,ids:['b'+i],x,z:0}));
  const targets=cells.map(c=>({id:c.ids[0]}));
  let reads=0;
  const geometry={dispose(){}};
  const api=rt.create({cells,targets},{
    read:async c=>{reads++;const id=c.ids[0];return {models:[{id}],lod:{[id]:{}}};},
    prepare:async data=>new Map([[data.models[0].id,{fmSquareLOD:{near:geometry,far:geometry},material:[]}]]),
    attach(){},detach(){}
  });
  const tick=async(x,now)=>{
    api.update({position:{x,z:0}},0,now);
    await Promise.resolve();await Promise.resolve();
  };
  await tick(-1,200);
  assert.equal(reads,1);
  for(let i=2;i<=5;i++)await tick(-1,200*i);
  assert.equal(api.active.size,5);
  for(let i=6;i<106;i++)await tick(i%2?-1:1,200*i);
  assert.equal(reads,5);
  assert(api.isActive('b4'));
  await tick(30,21200);
  assert(api.isActive('b5'));
  assert.equal(api.isActive('b4'),false);
  await tick(400,21400);
  assert.equal(api.active.size,0);
})().catch(err=>{console.error(err);process.exitCode=1;});
