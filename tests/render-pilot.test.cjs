const assert=require('node:assert/strict');
const {create,baseRatio}=require('../fm-data/render-pilot.js');
function feed(g,fps,seconds){let events=[];for(let i=0;i<Math.round(fps*seconds);i++){const e=g.tick(1000/fps);if(e)events.push(e)}return events}
let g=create(true);
assert.equal(g.scale,1);feed(g,60,10);assert.equal(g.scale,1);
feed(g,20,6);assert.equal(g.scale,.9);
feed(g,20,18);assert.equal(g.scale,.7);
feed(g,35,10);assert.equal(g.scale,.7);
feed(g,60,8);assert.ok(g.scale>.7&&g.scale<=1);
feed(g,60,80);assert.equal(g.scale,1);
g.setEnabled(false);feed(g,10,20);assert.equal(g.scale,1);assert.ok(g.fps<30);
g.setEnabled(true);feed(g,20,6);assert.equal(g.scale,.9);
g.reset(true);assert.equal(g.scale,1);assert.equal(g.fps,null);
feed(g,20,2);g.tick(5000);feed(g,20,3);assert.equal(g.scale,1);
for(let i=0;i<200;i++)g.tick(50,false);assert.equal(g.scale,1);
for(let q=0;q<3;q++)for(let dpr of [.66,1,1.25,2,3])assert.equal(baseRatio(q,dpr),[Math.min(dpr,.85),1,Math.min(dpr,1.15)][q]);
console.log('PASS: original ceilings, 30 FPS trigger, recovery, floor, manual and pause resets');
