const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),zlib=require('node:zlib');
const rt=require('../fm-data/city-stream-runtime.js');
const root=path.join(__dirname,'..');
const catalogCtx={window:{FM_DATA:{}}};vm.runInNewContext(fs.readFileSync(path.join(root,'fm-data/city-stream-catalog.js'),'utf8'),catalogCtx);
const catalog=catalogCtx.window.FM_DATA.cityStream;
const reg=JSON.parse(fs.readFileSync(path.join(root,'tools/city-stream-registry.json'),'utf8'));
const eager=JSON.parse(fs.readFileSync(path.join(root,'tools/square-import-registry.json'),'utf8'));
const all=[...Object.values(reg.models),...Object.values(eager.models)];
assert.equal(catalog.targets.length,Object.keys(reg.models).length);
assert.equal(catalog.cells.length,reg.totals.cells);
assert(catalog.targets.length>=352&&catalog.cells.length>=91&&all.length>=504);
assert.equal(Object.keys(reg.models).length,reg.totals.models);
assert.equal(new Set(all.map(m=>m.id)).size,all.length);
assert.equal(new Set(catalog.cells.map(c=>c.name)).size,catalog.cells.length);
assert.deepEqual(new Set(catalog.targets.map(t=>t.id)),new Set(Object.values(reg.models).map(m=>m.id)));
assert.deepEqual(new Set(catalog.cells.flatMap(c=>c.ids)),new Set(catalog.targets.map(t=>t.id)));
assert.equal(catalog.cells.flatMap(c=>c.ids).length,catalog.targets.length);
const registered=new Map(Object.entries(reg.models).map(([k,v])=>[v.id,[k,v]]));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
let count=0,textures=0;
for(const cell of catalog.cells){
 const p=fs.readFileSync(path.join(root,'fm-data',cell.file));assert.equal(sha(p),cell.sha256);assert.equal(p.length,cell.bytes);
 let name,encoded;vm.runInNewContext(p.toString(),{window:{FMCityStream:{payload:(n,b)=>{name=n;encoded=b;}}}});
 assert.equal(name,cell.name);const payload=JSON.parse(zlib.gunzipSync(Buffer.from(encoded,'base64')));
 assert.equal(payload.models.length,cell.ids.length);
 const ids=new Set(payload.models.map(m=>m.id));assert.deepEqual(ids,new Set(cell.ids));
 for(const m of payload.models){
  const [k,v]=registered.get(m.id);assert.equal(v.cell,cell.name);assert.equal(k,m.modelId);assert.equal(m.images.length,v.images);
  // Packed JSON uses Python floating formatting; compare actual geometry and
  // group semantics here, and exact SHA/repack in Python validation.
  const f=(key)=>{const a=Buffer.from(m[key],'base64');return new Float32Array(a.buffer.slice(a.byteOffset,a.byteOffset+a.byteLength));};
  assert.equal(f('p').length,m.vertices*3);assert.equal(f('c').length,m.vertices*3);
  assert(f('c').every(v=>Number.isFinite(v)&&v>=0&&v<=1.00001));assert(f('uv').every(Number.isFinite));
  assert.equal(payload.lod[m.id].vertices,m.vertices);assert.equal(payload.lod[m.id].triangles,v.farTriangles);assert.equal(m.triangles,v.nearTriangles);
  for(const image of m.images){assert(image.startsWith('data:image/png;base64,'));assert.equal(Buffer.from(image.split(',')[1],'base64').subarray(0,8).toString('hex'),'89504e470d0a1a0a');}
  count++;textures+=m.images.length;
 }
}
assert.equal(count,reg.totals.models);assert.equal(textures,reg.totals.textures);assert(textures>=1494);
(async()=>{
 const catalog={cells:[{name:'a',ids:['A','B'],x:0,z:0}],targets:[{id:'A'},{id:'B'}]};
 let fail=false;let attached=[],detached=[],disposed=0;
 const geo=()=>({dispose:()=>disposed++});
 const mesh=()=>({geometry:geo(),fmSquareLOD:{near:geo(),far:geo()},material:{dispose:()=>disposed++}});
 const api=rt.create(catalog,{testMode:true,read:async()=>({models:[{id:'A'},{id:'B'}],lod:{A:{},B:{}}}),
  prepare:async()=>new Map(fail?[['A',mesh()]]:[['A',mesh()],['B',mesh()]]),
  attach:(id,m)=>{attached.push(id)},detach:m=>detached.push(m)});
 const a={userData:{},visible:true},b={userData:{},visible:true};
 api.registerFallback('A',a);api.registerFallback('B',b);
 assert.equal(await api.forceLoad('a'),true);assert.equal(api.active.size,2);assert(!a.visible&&!b.visible);
 api.forceUnload('a');assert(a.visible&&b.visible);assert.equal(api.active.size,0);assert.equal(detached.length,2);assert(disposed>0);
 fail=true;assert.equal(await api.forceLoad('a'),false);assert(a.visible&&b.visible);assert.equal(api.active.size,0);
 // The Codespaces launcher pins lazy assets to the release's Git blob URL;
 // plain file/static serving keeps the original relative path.
 const raw=Buffer.from(JSON.stringify({models:[{id:'A'},{id:'B'}],lod:{A:{},B:{}}}));
 global.FM_CITY_STREAM_URLS={'city-stream/cell-100-100-00.js':'/build/test/fm-data/city-stream/cell-100-100-00.js'};
 let requested;
 global.document={createElement:()=>({remove(){}}),head:{appendChild(s){
   requested=s.src;queueMicrotask(()=>{rt.payload('a',zlib.gzipSync(raw).toString('base64'));s.onload();});
 }}};
 const pinned=rt.create({cells:[{name:'a',file:'city-stream/cell-100-100-00.js',ids:['A','B']}],targets:[{id:'A'},{id:'B'}]},
   {testMode:true,prepare:async()=>new Map([['A',mesh()],['B',mesh()]]),attach(){},detach(){}});
 assert.equal(await pinned.forceLoad('a'),true);assert.equal(requested,global.FM_CITY_STREAM_URLS['city-stream/cell-100-100-00.js']);
 pinned.forceUnload('a');delete global.document;delete global.FM_CITY_STREAM_URLS;
 console.log('PASS stream sources, geometry and textures, unique IDs, LODs, activation/unload, failed preparation and pinned URLs:',count,textures);
})().catch(err=>{console.error(err);process.exitCode=1;});
