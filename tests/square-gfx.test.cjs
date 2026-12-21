const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('node:assert/strict'),{createCanvas}=require('@napi-rs/canvas');
const root=path.join(__dirname,'..'),html=fs.readFileSync(root+'/Frydek-Mistek.html','utf8');
const read=f=>JSON.parse(fs.readFileSync(root+'/fm-data/'+f,'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const models=[...read('square-block-02.js'),...read('square-block-03.js')],ao=read('square-gfx-ao.js'),lod=read('square-block-lod.js'),rt=require('../fm-data/square-block-runtime.js');
const ctx={console,atob,window:{}};vm.createContext(ctx);
const start=html.indexOf('const t="160"'),end=html.indexOf('\n{\nconst $ =',start);vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);
const T=ctx.window.THREE;
(async()=>{
 const loader=async()=>createCanvas(8,8),makeCanvas=()=>createCanvas(1,1);
 const baseline=await rt.prepare(T,models,()=>40,true,loader,lod),pilot=await rt.prepare(T,models,()=>40,true,loader,lod,{gfx:true,ao,makeCanvas});
 assert.equal(pilot.size,4);let changedColor=0,changedUV=0,materials=new Set(),tex=new Set();
 for(const m of models){
  const before=baseline.get(m.id),after=pilot.get(m.id),b=before.geometry,a=after.geometry;
  assert.deepEqual(a.index.array,b.index.array);assert.deepEqual(a.groups,b.groups);
  assert.deepEqual(a.attributes.position.array,b.attributes.position.array);assert.deepEqual(a.attributes.normal.array,b.attributes.normal.array);assert.deepEqual(after.position,before.position);
  assert.equal(after.castShadow,false);assert.equal(after.receiveShadow,false);assert.equal(after.material.length,before.material.length);
  const c0=b.attributes.color.array,c1=a.attributes.color.array,u0=b.attributes.uv.array,u1=a.attributes.uv.array;
  for(let k=0;k<c0.length;k++){assert.ok(Number.isFinite(c1[k])&&c1[k]<=c0[k]+1e-6&&c1[k]>=c0[k]*.478-1e-6);if(c0[k]!==c1[k])changedColor++;}
  for(const g of a.groups)if(g.materialIndex)for(let k=g.start;k<g.start+g.count;k++){const i=a.index.array[k];assert.equal(u1[i*2],u0[i*2]);assert.equal(u1[i*2+1],u0[i*2+1]);}
  for(let i=0;i<u0.length;i++)if(u0[i]!==u1[i])changedUV++;
  assert.equal(after.fmSquareLOD.near.attributes.color,after.fmSquareLOD.far.attributes.color);
  if(ao[m.id]){assert.ok(after.material[0].map);materials.add(after.material[0]);tex.add(after.material[0].map);}
  else{assert.deepEqual(c0,c1);assert.deepEqual(u0,u1);}
 }
 assert.ok(changedColor>0&&changedUV>0);assert.equal(materials.size,1);assert.equal(tex.size,1);
 assert.ok(rt.plasterTile(makeCanvas).toBuffer('image/png').equals(rt.plasterTile(makeCanvas).toBuffer('image/png')));
 console.log('PASS pilot: original positions/index/normals/material groups, original image UV, AO bounds, shared material and texture, unaffected sibling, shared LOD attributes');
 console.log(JSON.stringify({changedColor,changedUV,pilotModels:Object.keys(ao).length,aoBytes:Object.values(ao).reduce((s,e)=>s+Buffer.from(e.factor,'base64').length,0),textureSize:256}));
})().catch(e=>{console.error(e);process.exit(1)});
