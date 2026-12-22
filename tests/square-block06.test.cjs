const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8');
const read=f=>JSON.parse(fs.readFileSync(path.join(root,'fm-data',f),'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const first=read('square-block-01.js'),second=read('square-block-02.js'),third=read('square-block-03.js'),fourth=read('square-block-04.js'),fifth=read('square-block-05.js'),sixth=read('square-block-06.js'),models=[...first,...second,...third,...fourth,...fifth,...sixth],lod=read('square-block-lod.js'),rt=require('../fm-data/square-block-runtime.js');
const ctx={console,atob,window:{}};vm.createContext(ctx);
const start=html.indexOf('const t="160"'),end=html.indexOf('\n{\nconst $ =',start);
vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);const T=ctx.window.THREE;
(async()=>{
 assert.deepEqual(sixth.map(m=>m.id),['BU.31947297','BU.29274922']);
 assert.equal(new Set(models.map(m=>m.id)).size,12);
 let near=0,far=0,nearVertices=0,farVertices=0,nearBytes=0,farBytes=0,groups=0,farGroups=0;
 function validate(m,limit){
   const g=rt.geometry(T,m);
   assert.equal(g.index.array.constructor.name,'Uint16Array');assert.equal(g.index.count,m.triangles*3);
   for(const a of Object.values(g.attributes))assert.ok(a.array.every(Number.isFinite));
   assert.ok(g.index.array.every(i=>i<m.vertices));let s=0;
   for(const [a,count,slot] of m.groups){assert.equal(a,s);assert.ok(count%3===0);assert.ok(slot<=limit);s+=count;}
   assert.equal(s,g.index.count);return Object.values(g.attributes).reduce((s,a)=>s+a.array.byteLength,g.index.array.byteLength);
 }
 for(const m of models){
   assert.ok(m.overlap>.93);
   nearBytes+=validate(m,m.images.length);farBytes+=Buffer.from(lod[m.id].i,'base64').byteLength;
   assert.equal(lod[m.id].maxClusterDeviationM,0);
   assert.ok(lod[m.id].triangles<m.triangles);
   assert.equal(lod[m.id].groups.length,m.groups.length);
   const full=rt.geometry(T,m),simple=rt.lodGeometry(T,full,lod[m.id]);
   for(const [name,attr] of Object.entries(full.attributes))assert.equal(simple.attributes[name],attr);
   const triangles=new Set();for(let i=0;i<full.index.count;i+=3)triangles.add(full.index.array.slice(i,i+3).join(','));
   for(let i=0;i<simple.index.count;i+=3)assert.ok(triangles.has(simple.index.array.slice(i,i+3).join(',')));
   near+=m.triangles;far+=lod[m.id].triangles;nearVertices+=m.vertices;farVertices+=lod[m.id].referencedVertices;groups+=m.groups.length;farGroups+=lod[m.id].groups.length;
 }
 const meshes=await rt.prepare(T,models,()=>40,true,async()=>({width:512,height:512}),lod);assert.equal(meshes.size,12);
 for(const m of models){
   const mesh=meshes.get(m.id),g=mesh.geometry,l=mesh.fmSquareLOD;
   assert.equal(g,l.near);assert.equal(mesh.position.y,40);assert.equal(mesh.position.x,m.x);assert.equal(mesh.position.z,m.z);
   assert.equal(rt.selectLOD(mesh,159*159),false);assert.equal(mesh.geometry,g);
   assert.equal(rt.selectLOD(mesh,161*161),true);assert.equal(mesh.geometry,l.far);
   assert.equal(rt.selectLOD(mesh,150*150),true);assert.equal(mesh.geometry,l.far);
   assert.equal(rt.selectLOD(mesh,134*134),false);assert.equal(mesh.geometry,g);
   assert.equal(mesh.castShadow,false);assert.equal(mesh.receiveShadow,false);
 }
 const noLod=await rt.prepare(T,second,()=>40,true,async()=>({width:512,height:512}),{});assert.equal(noLod.size,2);
 for(const m of noLod.values()){assert.equal(m.fmSquareLOD,undefined);assert.equal(rt.selectLOD(m,100000000),false);}
 const broken=await rt.prepare(T,second,()=>40,true,async()=>({width:512,height:512}),{[second[0].id]:{p:'invalid'}});
 assert.equal(broken.size,2);assert.equal(broken.get(second[0].id).fmSquareLOD,undefined);
 const a=html.indexOf('  indexBuilding(b);\n  // Visual-only substitution:'),b=html.indexOf('  if(PEK_191[id]',a);
 const branch=new Function('b','id','indexBuilding','FM_SQUARE_BLOCK','FM_SQUARE_RINGS','scene','OUTER_CULL',html.slice(html.indexOf('function attachCityModel('),html.indexOf('function roofModel('))+html.slice(a,b)+'\nreturn "old";');
 for(const m of sixth){const ring=[[0,0],[1,0],[1,1]],old=[m.id,'old',[ring],38,52,false],indexed=[],cull=[],rings=new Set(),added=[];
 assert.equal(branch(old,m.id,o=>indexed.push(o),meshes,rings,{add:o=>added.push(o)},cull),undefined);
 assert.equal(indexed[0],old);assert.equal(cull.length,1);assert.equal(added[0],meshes.get(m.id));assert.ok(rings.has(ring));}
 assert.ok(html.includes('window.FMSquareBlock.selectLOD(e.o,x*x+y*y+z*z,q)'));
 const enhanced=await rt.prepare(T,fifth,()=>40,true,async()=>({width:512,height:512}),lod,{anisotropy:4});
 for(const mesh of enhanced.values())for(const mat of mesh.material)if(mat.map)assert.equal(mat.map.anisotropy,4);
 for(const mesh of meshes.values())for(const mat of mesh.material)if(mat.map)assert.equal(mat.map.anisotropy,1);
 console.log('PASS: new geometry, full detail fallback, LOD switch/hysteresis, malformed LOD fallback, unchanged collision index, bounds/groups');
 console.log(JSON.stringify({near,far,nearVertices,farVertices,nearBytes,farBytes,groups,farGroups,images:models.reduce((s,m)=>s+m.images.length,0)}));
})().catch(e=>{console.error(e);process.exit(1)});
