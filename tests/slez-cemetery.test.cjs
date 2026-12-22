const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Frydek-Mistek.html','utf8');
const read=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)+1));
const O=JSON.parse(JSON.parse(fs.readFileSync('fm-data/outer.js','utf8').split('JSON.parse(')[1].split(');')[0]));
const indexed=[],rendered=[],ctx={console,atob,clamp:(v,a,b)=>Math.max(a,Math.min(v,b)),groundMesh:(x,z)=>.01*x-.04*z,OUTER_CULL:[],
 scene:{add:o=>rendered.push(o)},indexBuilding:b=>indexed.push(b)};
ctx.window=ctx;vm.createContext(ctx);
vm.runInContext('{'+read('const t="160"','\n{\nconst $ =')+'\nwindow.THREE=THREE;}'+read('function pointSegment(x,z,a,b)','function rng(seed)')+read('function rng(seed)','const rand=rng(479001);')+read('const SLEZ_CEMETERY=','function slezskaVerifiedDetails('),ctx);
const {gate,stones}=ctx.slezCemeteryPlan(O.t);
assert.equal(new Set(stones.map(s=>s.section)).size,7);
assert(gate[0][0]-gate[1][0]>4);
ctx.slezCemetery(O);
assert.equal(rendered.length,3);assert.equal(indexed.length,5);
for(const mesh of rendered){
 assert(mesh.instanceMatrix.array.every(Number.isFinite));
 assert(mesh.boundingSphere.radius>0);
}
const paths=O.r.filter(r=>['688975347','688975348'].includes(r.at(-1)));
assert.equal(paths.length,2);
function distance(x,z,a,b){
 const dx=b[0]-a[0],dz=b[1]-a[1];
 const t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz)));
 return Math.hypot(x-a[0]-t*dx,z-a[1]-t*dz);
}
for(const r of paths)for(let i=1;i<r[4].length;i++){
 const a=r[4][i-1],b=r[4][i];
 for(const s of stones)assert(distance(s.x,s.z,a,b)>1.4);
 for(const [x,z] of gate)assert(distance(x,z,a,b)>1.6);
 for(const wall of indexed){
  const [u,v]=wall[2][0];
  for(let n=0;n<=100;n++)assert(distance(a[0]+(b[0]-a[0])*n/100,a[1]+(b[1]-a[1])*n/100,u,v)>1.4);
 }
}
console.log('Slezská',stones.length,'markers, 7 sections, 2 clear paths');

assert(ctx.slezCemeteryClear(2542.3,2000.8));
assert(!ctx.slezCemeteryClear(2600,2000));
assert(!ctx.slezCemeteryClear(2530,1950));
for(const r of paths)for(const [x,z] of r[4])assert(ctx.slezCemeteryClear(x,z));
for(const s of stones)assert(ctx.slezCemeteryClear(s.x,s.z));
