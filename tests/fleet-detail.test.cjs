const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync('Frydek-Mistek.html','utf8');
const ctx={console,atob,FM_DATA:{},fleet:{}};
ctx.window=ctx;vm.createContext(ctx);
const slice=(a,b)=>h.slice(h.indexOf(a),h.indexOf(b,h.indexOf(a)+1));
vm.runInContext('{'+slice('const t="160"','\n{\nconst $ =')+'\nwindow.THREE=THREE;}',ctx);
for(const file of ['traffic-fleet174','batch-car-exteriors','batch-car-oct14','octavia_estate']){
 vm.runInContext(fs.readFileSync('fm-data/'+file+'.js','utf8'),ctx);
}
vm.runInContext(slice('function polBuilder()', '// Smooth lofted')+'\nconst FLEET174_GEO={};\n'+slice('function fleet174Geometry(','function cityModels('),ctx);
for(const kind of Object.keys(ctx.FM_DATA.trafficFleet174)){
 ctx.fleet[kind]={track:.75,tire:.33,wheelbase:2.6,H:1.55};
 const raw=kind==='octestate'?ctx.FM_DATA.octaviaEstate:ctx.FM_DATA.batchCars[kind];
 const sourceCount=Object.values(raw).reduce((sum,t)=>sum+Buffer.from(t[2],'base64').length/2,0);
 const levels=['hi','mid','lo'].map(level=>{
  const g=ctx.fleet174Geometry(kind,level);
  const a=g.attributes;
  for(const name of ['position','normal','color','fmPG']){
   assert.equal(a[name].count,a.position.count);
   assert(a[name].array.every(Number.isFinite));
  }
  assert(g.userData.len>3&&g.userData.len<6);
  assert.equal(g,ctx.fleet174Geometry(kind,level));
  return a.position.count;
 });
 assert.equal(levels[0],sourceCount+8*12*4*3);
 assert(levels[0]>levels[1]&&levels[1]>=levels[2]);
}
