const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8');
const models=JSON.parse(fs.readFileSync(path.join(root,'fm-data/square-block-01.js'),'utf8').replace('window.FM_DATA.squareBlock01=','').replace(/;\s*$/,''));
const rt=require('../fm-data/square-block-runtime.js');
const ctx={console,atob,window:{}};vm.createContext(ctx);
const start=html.indexOf('const t="160"'),end=html.indexOf('\n{\nconst $ =',start);
vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);const T=ctx.window.THREE;
(async()=>{
 assert.deepEqual(models.map(m=>m.id),['BU.29274911','BU.31947050']);
 let tris=0,bytes=0,slots=0;
 for(const m of models){
  const g=rt.geometry(T,m);
  assert.equal(g.index.array.constructor.name,'Uint16Array');assert.equal(g.index.count,m.triangles*3);
  assert.ok(g.attributes.position.array.every(Number.isFinite));assert.ok(g.attributes.normal.array.every(Number.isFinite));assert.ok(g.attributes.uv.array.every(Number.isFinite));assert.ok(g.index.array.every(i=>i<m.vertices));
  let start=0;for(const [a,count,slot] of m.groups){assert.equal(a,start);assert.ok(count%3===0);assert.ok(slot<=m.images.length);start+=count;}assert.equal(start,g.index.count);
  for(const a of Object.values(g.attributes))bytes+=a.array.byteLength;bytes+=g.index.array.byteLength;
  tris+=m.triangles;slots+=m.groups.length;assert.ok(m.overlap>.93);
 }
 assert.equal(tris,35338);assert.equal(slots,8);
 const fakeImg=async()=>({width:512,height:512});
 let result=await rt.prepare(T,models,()=>40,true,fakeImg);assert.equal(result.size,2);
 for(const m of models){const mesh=result.get(m.id);assert.equal(mesh.position.y,40);assert.equal(mesh.position.x,m.x);assert.equal(mesh.position.z,m.z);assert.equal(mesh.castShadow,false);assert.equal(mesh.receiveShadow,false);assert.equal(mesh.matrixAutoUpdate,false);}
 result=await rt.prepare(T,models,()=>{throw Error('disabled should not load');},false,fakeImg);assert.equal(result.size,0);
 result=await rt.prepare(T,models,()=>40,true,async u=>{if(u===models[0].images[0])throw Error('intentional decode failure');return fakeImg();});assert.equal(result.size,1);assert.ok(result.has(models[1].id));
 // Exercise exact early-return branch from real HTML with same old record.
 const a=html.indexOf('  indexBuilding(b);\n  // Visual-only substitution:'),b=html.indexOf('  if(PEK_191[id]',a);assert.ok(a>0&&b>a);
 const ring=[[0,0],[1,0],[1,1]],old=[models[1].id,'old',[ring],38,52,false],indexed=[],added=[],cull=[];
 const branch=new Function('b','id','indexBuilding','FM_SQUARE_BLOCK','FM_SQUARE_RINGS','scene','OUTER_CULL',html.slice(html.indexOf('function attachCityModel('),html.indexOf('function roofModel('))+html.slice(a,b)+'\nreturn "old";');
 let rings=new Set();assert.equal(branch(old,old[0],x=>indexed.push(x),result,rings,{add:x=>added.push(x)},cull),undefined);assert.equal(indexed[0],old);assert.equal(added.length,1);assert.equal(cull.length,1);assert.ok(rings.has(ring));
 assert.equal(branch(old,old[0],x=>indexed.push(x),new Map(),new Set(),{add:()=>assert.fail()},[]),'old');assert.equal(indexed[1],old);
 console.log('PASS: geometry, groups, uint16, exact old collision index, disabled and per-house image failure fallback, culling registration');
 console.log(JSON.stringify({triangles:tris,vertices:models.reduce((s,m)=>s+m.vertices,0),drawGroups:slots,packedGeometryBytes:bytes,textureCount:models.reduce((s,m)=>s+m.images.length,0)}));
})().catch(e=>{console.error(e);process.exit(1)});
