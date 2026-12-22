const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('node:assert/strict'),{createCanvas}=require('@napi-rs/canvas');
const root=path.join(__dirname,'..'),html=fs.readFileSync(root+'/Frydek-Mistek.html','utf8');
const read=f=>JSON.parse(fs.readFileSync(root+'/fm-data/'+f,'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const ao=read('square-gfx-ao.js'),glass=read('square-gfx-glass.js'),lod=read('square-block-lod.js'),rt=require('../fm-data/square-block-runtime.js');
const ctx={console,atob,Uint8Array,window:{}};vm.createContext(ctx);
const start=html.indexOf('const t="160"'),end=html.indexOf('\n{\nconst $ =',start);vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);
const T=ctx.window.THREE;
(async()=>{
 const night={value:1},lit=new Set();
 let buildings=0;
 for(const f of fs.readdirSync(root+'/fm-data').filter(f=>/^square-block-\d\d\.js$/.test(f))){
  const models=read(f).filter(m=>m.name.startsWith('Zámecké nám.'));
  if(!models.length)continue;
  const meshes=await rt.prepare(T,models,()=>40,true,async()=>createCanvas(8,8),lod,
   {gfx:true,gfx2:true,ao,glass,night,makeCanvas:()=>createCanvas(1,1),lamps:[{x:1100,y:44,z:1045}]});
  let atlas;
  for(const m of models){
   const mesh=meshes.get(m.id),g=mesh.geometry,attr=g.attributes.fmPane;
   assert.equal(attr.count,m.vertices);
   assert.equal(attr,mesh.fmSquareLOD.far.attributes.fmPane);
   assert.equal(g.groups.length,m.groups.length);
   const entry=glass[m.id],ids=new Set(rt.decode(entry.indices,entry.indexType==='u32'?Uint32Array:Uint16Array));
   if(m.id==='BU.31947297')assert.equal(entry.panes-entry.openings,4);
   for(let i=0;i<m.vertices;i++)assert.equal(attr.getZ(i)>0,ids.has(i));
   const shader={vertexShader:"#include <begin_vertex>",fragmentShader:"#include <opaque_fragment>",uniforms:{}};
   mesh.material[0].onBeforeCompile(shader);
   assert.equal(shader.uniforms.fmDusk,night);
   const texture=shader.uniforms.fmRooms.value;
   atlas??=texture;
   assert.equal(texture,atlas);
   assert.equal(texture.image.width,1024);
   assert.equal(texture.image.height,1024);
   assert.equal(texture.flipY,false);
   assert.equal(g.attributes.fmStyle,mesh.fmSquareLOD.far.attributes.fmStyle);
   if(m.id==='BU.31947297')assert.equal(g.attributes.fmStyle.array[0],0);
   if(m.id==='BU.29274274')assert.equal(g.attributes.fmStyle.array[0],1);
   assert(shader.vertexShader.includes('cameraPosition'));
   assert(shader.fragmentShader.includes('texture2D(fmRooms'));
   assert(shader.fragmentShader.includes('outgoingLight+=fmDusk'));
   if(attr.array.some((v,i)=>i%4===3&&v>0))lit.add(m.id);
   buildings++;
  }
 }
 assert.equal(buildings,31);
 assert(lit.size>0&&lit.size<buildings);
})();
