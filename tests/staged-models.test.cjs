const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8');
const read=f=>JSON.parse(fs.readFileSync(path.join(root,'fm-data',f),'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const rt=require('../fm-data/square-block-runtime.js'),reg=JSON.parse(fs.readFileSync(path.join(root,'tools/square-import-registry.json'),'utf8'));
const blocks=[...new Set(Object.values(reg.models).filter(v=>v.block>=13).map(v=>v.block))].sort((a,b)=>a-b);
const models=blocks.flatMap(n=>read('square-block-'+String(n).padStart(2,'0')+'.js'));
const lod=Object.assign({},...blocks.map(n=>read('square-block-lod-'+String(n).padStart(2,'0')+'.js')));
const ctx={console,atob,window:{}};vm.createContext(ctx);
const start=html.indexOf('const t="160"'),end=html.indexOf('\n{\nconst $ =',start);
vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);const T=ctx.window.THREE;
(async()=>{
 assert.ok(models.length>0);
 let sourceImages=0,near=0,far=0;
 for(const m of models){
  const g=rt.geometry(T,m),l=rt.lodGeometry(T,g,lod[m.id]);
  assert.ok(m.overlap>.75);
  for(const a of Object.values(g.attributes))assert.ok(a.array.every(Number.isFinite));
  assert.ok(g.attributes.color.array.every(x=>x>=0&&x<=1));
  assert.ok(g.index.array.every(i=>i<m.vertices));assert.ok(l.index.array.every(i=>i<m.vertices));
  assert.ok(l.index.count<=g.index.count);
  for(const [name,attr] of Object.entries(g.attributes))assert.equal(l.attributes[name],attr);
  let p=0;for(const [first,count,slot] of m.groups){assert.equal(first,p);assert.ok(count%3===0);assert.ok(slot<=m.images.length+(m.extraMaterials||[]).length);p+=count}
  assert.equal(p,g.index.count);near+=m.triangles;far+=lod[m.id].triangles;
  for(const img of m.images){const data=Buffer.from(img.split(',')[1],'base64');assert.equal(data.subarray(0,8).toString('hex'),'89504e470d0a1a0a');assert.ok(data.readUInt32BE(16)>0&&data.readUInt32BE(20)>0);sourceImages++;}
 }
 const decode=async u=>{const b=Buffer.from(u.split(',')[1],'base64');return {width:b.readUInt32BE(16),height:b.readUInt32BE(20)}};
 const meshes=await rt.prepare(T,models,()=>31.5,true,decode,lod);
 assert.equal(meshes.size,models.length);
 for(const m of models){const mesh=meshes.get(m.id);assert.equal(mesh.position.x,m.x);assert.equal(mesh.position.z,m.z);assert.equal(mesh.position.y,31.5);
  assert.ok(mesh.material.every(x=>x.vertexColors));assert.equal(mesh.material.length,1+m.images.length+(m.extraMaterials||[]).length);
  for(let i=0;i<m.images.length;i++){assert.ok(mesh.material[i+1].map);assert.equal(mesh.material[i+1].map.colorSpace,T.SRGBColorSpace);}
  assert.equal(rt.selectLOD(mesh,200*200),true);assert.equal(rt.selectLOD(mesh,20*20),false);
 }
 const first=models.find(m=>m.images.length);
 if(first){const bad=await rt.prepare(T,[first],()=>31.5,true,async()=>{throw Error('test texture decode failure')},lod);assert.equal(bad.size,0);}
 console.log('PASS staged model geometry, source PNG headers, finite RGB and UV, material slots, LODs, ground anchor and failure fallback',JSON.stringify({models:models.length,sourceImages,near,far}));
})().catch(e=>{console.error(e);process.exit(1)});
