const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'../Frydek-Mistek.html'),'utf8');
const ctx={};
const i=html.indexOf('const lampSources=[];'),j=html.indexOf('const lighting=',i);
assert(i>0&&j>i);
vm.runInNewContext(html.slice(i,j)+';this.lamps=lampSources;',ctx);
function add(x,z){
  const lamp={x,z,order:ctx.lamps.length};
  ctx.lamps.push(lamp);ctx.indexLamp(lamp);
}
function check(x,z){
  const dist=p=>(x-p.x)**2+(z-p.z)**2;
  const expected=[...ctx.lamps].sort((a,b)=>dist(a)-dist(b)).slice(0,8);
  assert.deepEqual([...ctx.closestLamps(x,z,8)],expected);
}
check(0,0);
add(500,500);check(-1,-1);
for(let x=-600;x<=600;x+=20)for(let z=-100;z<=100;z+=20)add(x,z);
for(const x of [-800,-160,-.5,0,79.999,80,480,500,700]){
  for(const z of [-200,-80,-1,0,1,100,480])check(x,z);
}
