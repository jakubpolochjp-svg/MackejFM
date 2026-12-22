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
  assert(g.index.array.every(i=>i<a.position.count));
  assert(a.position.count<g.index.count);
  return g.index.count;
 });
 assert.equal(levels[0],sourceCount+8*12*4*3+ctx.fleet174Liner(kind,true).index.count);
 for(const cabin of [true,false]){
  const liner=ctx.fleet174Liner(kind,cabin),edges=new Map(),idx=liner.index.array;
  for(let i=0;i<idx.length;i+=3)for(let j=0;j<3;j++){
   const a=idx[i+j],b=idx[i+(j+1)%3],key=Math.min(a,b)+','+Math.max(a,b);
   edges.set(key,(edges.get(key)||0)+1);
  }
  assert([...edges.values()].every(n=>n===2));
  liner.computeBoundingBox();
  if(!cabin)assert(liner.boundingBox.max.y<.6);
 }
 assert(levels[0]>levels[1]&&levels[1]>=levels[2]);
}
const T=ctx.THREE;
Object.assign(ctx,{camera:{position:new T.Vector3()},POL:{quality:1},lighting:{night:0},polActorO:new T.Object3D(),npcTint:new T.Color(),FMC:{trafficPaint:()=>0x778899}});
vm.runInContext(slice('function drawActors(list,origin)','\n}')+'\n}',ctx);
const makeMesh=g=>new T.InstancedMesh(g,new T.MeshBasicMaterial(),1);
for(const kind of Object.keys(ctx.fleet)){
 const L=Object.fromEntries(['hi','mid','lo'].map(k=>[k,{mesh:makeMesh(ctx.fleet174Geometry(kind,k))}]));
 const cars=[{carKind174:kind,x:0,y:0,z:0,yaw:0,style:1,edge:true}];
 cars.parts={motor:true,types:[{L,len:4}],idx:{[kind]:0},U:{uHead:{},uTail:{}},shadow:makeMesh(new T.PlaneGeometry())};
 for(const [d,level] of [[5,'hi'],[15,'hi'],[17,'mid'],[14,'mid'],[12,'hi'],[55,'mid'],[60,'lo'],[52,'lo'],[49,'mid'],[155,null],[7,'hi']]){
  ctx.camera.position.x=d;
  ctx.drawActors(cars,{x:300,z:0});
  assert.deepEqual(Object.keys(L).filter(k=>L[k].mesh.visible),level?[level]:[]);
  assert.equal(cars.parts.shadow.count,level?1:0);
 }
}

// Parked and moving cars share the same bands. Test both crossing directions.
vm.runInContext(slice('var MK_PARKED=null','// white bay lines'),ctx);
ctx.camera=new T.PerspectiveCamera();
ctx.state={mode:false};
const pools={};
for(const level of ['hi','mid','lo']){
 const mesh=makeMesh(ctx.fleet174Geometry('brok',level));
 mesh.userData.cap=1;
 pools[level]=mesh;
}
ctx.MK_PARKED={items:[{x:0,y:0,z:0,key:'brok',ang:0,col:new T.Color()}],pools:{brok:pools},o:new T.Object3D()};
for(const [d,level] of [[5,'hi'],[16,'hi'],[18,'mid'],[14,'mid'],[12,'hi'],[58,'mid'],[61,'lo'],[52,'lo'],[49,'mid'],[160,null]]){
 ctx.camera.position.z=d;
 ctx.mkParkedFrame(true);
 assert.deepEqual(Object.keys(pools).filter(k=>pools[k].visible),level?[level]:[]);
}
