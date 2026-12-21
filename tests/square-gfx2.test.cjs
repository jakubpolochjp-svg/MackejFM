const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('node:assert/strict'),{createCanvas}=require('@napi-rs/canvas');
const root=path.join(__dirname,'..'),html=fs.readFileSync(root+'/Frydek-Mistek.html','utf8');
const read=f=>JSON.parse(fs.readFileSync(root+'/fm-data/'+f,'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const models=[...read('square-block-02.js'),...read('square-block-03.js')],ao=read('square-gfx-ao.js'),glass=read('square-gfx-glass.js'),lod=read('square-block-lod.js'),rt=require('../fm-data/square-block-runtime.js');
const ctx={console,atob,window:{}};vm.createContext(ctx);
const start=html.indexOf('const t="160"'),end=html.indexOf('\n{\nconst $ =',start);vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);
const T=ctx.window.THREE;
(async()=>{
 const loader=async()=>createCanvas(8,8),makeCanvas=()=>createCanvas(1,1),base={gfx:true,ao,makeCanvas};
 const before=await rt.prepare(T,models,()=>40,true,loader,lod,base),after=await rt.prepare(T,models,()=>40,true,loader,lod,{...base,gfx2:true,glass});
 const shadow=await rt.prepare(T,models,()=>40,true,loader,lod,{...base,gfx2:true,glass,shadow:true});
 assert.equal(after.size,4);let changes=0,panes=0;
 for(const m of models){
  const b=before.get(m.id),a=after.get(m.id),s=shadow.get(m.id);
  for(const field of ['position','normal','uv'])assert.deepEqual(a.geometry.attributes[field].array,b.geometry.attributes[field].array);
  assert.deepEqual(a.geometry.index.array,b.geometry.index.array);assert.deepEqual(a.geometry.groups,b.geometry.groups);
  assert.equal(a.material.length,b.material.length);assert.equal(a.castShadow,false);assert.equal(a.receiveShadow,false);
  assert.equal(s.castShadow,!!glass[m.id]);assert.equal(s.receiveShadow,!!glass[m.id]);assert.equal(s.matrixAutoUpdate,false);
  const c0=b.geometry.attributes.color.array,c1=a.geometry.attributes.color.array,entry=glass[m.id],ids=new Set(entry?rt.decode(entry.indices,Uint16Array):[]);
  const source=rt.geometry(T,m).attributes.color.array;
  const fn=fs.readdirSync(root+'/square-block-source').find(f=>f.startsWith(m.modelId)&&f.endsWith('.glb'));
  const bytes=fs.readFileSync(root+'/square-block-source/'+fn),glb=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)));
  const glassColors=glb.materials.filter(x=>/sklo|zaskl|glass/i.test(x.name||'')&&(x.alphaMode||'OPAQUE')==='OPAQUE'&&!x.pbrMetallicRoughness.baseColorTexture).map(x=>x.pbrMetallicRoughness.baseColorFactor.slice(0,3));
  for(let i=0;i<c0.length;i++){
   assert.ok(Number.isFinite(c1[i])&&c1[i]>=0&&c1[i]<=1);
   if(!ids.has(Math.floor(i/3)))assert.equal(c1[i],c0[i]);else if(c1[i]!==c0[i]){changes++;assert.ok(glassColors.some(rgb=>rgb.every((v,k)=>Math.abs(source[i-i%3+k]-v)<1e-6)));}
  }
  if(entry)panes+=entry.panes;
  assert.equal(a.fmSquareLOD.near.attributes.color,a.fmSquareLOD.far.attributes.color);
 }
 assert.equal(panes,88);assert.ok(changes>0);assert.equal(rt.lightProfile(1153,1100,0).strength,1);
 assert.equal(rt.lightProfile(1153,1100,1).strength,0);assert.equal(rt.lightProfile(2000,1100,0).strength,0);
 assert.ok(rt.lightProfile(1250,1100,0).strength>0&&rt.lightProfile(1250,1100,0).strength<1);
 console.log('PASS: exact glass-only RGB change, geometry/UV/groups/material count unchanged, shared LOD, shadow opt-in only, local light fade/night');
 console.log(JSON.stringify({glassComponents:panes,changedChannels:changes}));
})().catch(e=>{console.error(e);process.exit(1)});
