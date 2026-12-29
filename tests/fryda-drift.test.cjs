const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'../Frydek-Mistek.html'),'utf8');
const env={};
vm.runInNewContext(html.slice(html.indexOf('const driftPoint='),html.indexOf('// End of drift rules.'))+
  'this.rules={driftRun,driftStep,driftCrash,driftPierHit,gates:DRIFT_GATES}',env);
const {driftRun,driftStep,driftCrash,driftPierHit,gates}=env.rules;
assert.equal(gates.length,10);
function car(g,d,offset=0,slip=.41,speed=10){
  return {x:g.x+d*g.dx-offset*g.dz,z:g.z+d*g.dz+offset*g.dx,speed,slip};
}
const first=gates[0];
function cross(offset,slip,speed){
  const d=driftRun(car(first,-1,offset));
  driftStep(d,car(first,.02,offset,slip,speed),.1);
  return d;
}
assert.equal(cross(0,0,10).score,0);
assert.equal(cross(0,.41,-10).passes,0);
assert.equal(cross(first.half+.01,.6,12).passes,0);
const run=driftRun(car(first,-1));
for(let i=0;i<60;i++)driftStep(run,car(first,-1,0,0,0),.1);
assert.equal(run.left,75);
for(const [i,g] of gates.entries()){
  // Approach each checkpoint from the correct side.
  Object.assign(run,{x:g.x-g.dx*1.1,z:g.z-g.dz*1.1});
  driftStep(run,car(g,-.1),.1);
  const old=run.score;
  driftStep(run,car(g,.4),.05);
  assert.equal(run.passes,i+1);
  assert.equal(run.chain,Math.min(i+1,5));
  assert(run.score>old);
}
const saved=run.score;
driftCrash(run);
assert.equal(run.chain,0);
assert.equal(run.score,saved);
assert.equal(driftStep(run,{x:10,z:200,speed:14},.02),'out');
const timed=driftRun(car(first,-1));
timed.left=.03;
assert.equal(driftStep(timed,car(first,-.7),.04),'finish');
const pier={x:2,z:3,r:.6,deck:13},spec={width:.94,length:2.36};
assert(driftPierHit(2,5.7,0,7,spec,[pier]));
assert(!driftPierHit(2,5.7,Math.PI/2,7,spec,[pier]));
assert(!driftPierHit(2,3,0,14,spec,[pier]));
