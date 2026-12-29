const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const read = f => fs.readFileSync(path.join(root,f),'utf8');
const models = JSON.parse(read('tools/city-stream-registry.json')).models;
const plan = JSON.parse(read('tools/staged-map-plan.json')).models;
const catalog = JSON.parse(read('fm-data/city-stream-catalog.js').split('=',2)[1].replace(/;\s*$/,''));
for(const numbers of [['BP-20189982','BP-20189991'],['BP-20190000','BP-20190018']]){
  const pair = numbers.map(key=>models[key]);
  assert.equal(pair[0].cell,pair[1].cell);
  const cell = catalog.cells.find(c=>c.name===pair[0].cell);
  const dir = path.dirname(plan.find(p=>p.modelId===numbers[0]).manifest);
  const qa = JSON.parse(read(dir+'/row-geometry-qa.json'));
  for(const [i,key] of numbers.entries()){
    assert(cell.ids.includes(pair[i].id));
    assert.equal(pair[i].sourceSHA256,qa.modelSHA256[key]);
  }
  for(const seam of qa.pairs[0].segments){
    assert.equal(seam.wallUnresolved,0);
    assert.deepEqual(seam.roofMiss,[]);
    assert(seam.roofProjectionOverlapM2<1e-5);
  }
}

// Exercise the actual packed models against the game's height grid.
const vm=require('node:vm');
const html=read('Frydek-Mistek.html');
const data=JSON.parse(JSON.parse(read('fm-data/world.js').split('JSON.parse(')[1].split(');')[0]));
const ctx={data,atob};
function source(name){
  const start=html.indexOf('\nfunction '+name+'(');
  assert(start>=0);
  return html.slice(start,html.indexOf('\n}',start)+2);
}
vm.runInNewContext(`
const {width:W,depth:D,cols,rows,buildings}=data,terrainGrid=480;
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const terrain=raster(data.ground),ground=(x,z)=>sample(terrain,x,z);
const localPublicTieGround=(x,z,y)=>y,zamFineCell=()=>false;
const STAR_TIE_STATE=null,BRUZ_TIE_STATE=null;
`+['raster','sample','groundMeshRaw','groundMesh','squareEntryGround','fitStreetFoundation'].map(source).join('\n'),ctx);
const origins={};
for(const key of ['BP-20189982','BP-20189991','BP-20190000','BP-20190018','BP-20207930','BP-20192983']){
  const entry=models[key];
  const payload=read('fm-data/city-stream/'+entry.cell+'.js').split('"')[3];
  const m=JSON.parse(require('node:zlib').gunzipSync(Buffer.from(payload,'base64'))).models.find(r=>r.id===entry.id);
  const y=ctx.squareEntryGround(m.x,m.z,m);
  origins[key]=y-m.bpv;
  const pos=new Float32Array(Uint8Array.from(Buffer.from(m.p,'base64')).buffer);
  const before=pos.slice();
  const position={count:pos.length/3,getX:i=>pos[i*3],getY:i=>pos[i*3+1],getZ:i=>pos[i*3+2],setY:(i,v)=>pos[i*3+1]=v};
  const geometry={attributes:{position},computeBoundingBox(){},computeBoundingSphere(){}};
  ctx.fitStreetFoundation(m.id,{geometry,position:{x:m.x,y,z:m.z}});
  let skirt=0,door=0;
  for(let i=0;i<pos.length;i+=3){
    const floor=ctx.groundMesh(m.x+pos[i],m.z+pos[i+2]);
    const height=pos[i+1]+y-floor;
    const old=before[i+1];
    if(old<-1){skirt++;assert(height<-.2,key);}
    if(old>=.9)assert.equal(pos[i+1],old);
    const sill={'BP-20190000':.10,'BP-20190018':.03,'BP-20207930':.04}[key];
    if(Math.abs(old-sill)<.005){door++;assert(height>0&&height<.25,key+' '+height);}
  }
  assert(skirt>0);
  if(['BP-20190000','BP-20190018','BP-20207930'].includes(key))assert(door>0);
}
assert.equal(origins['BP-20189982'],origins['BP-20189991']);
assert.equal(origins['BP-20190000'],origins['BP-20190018']);
