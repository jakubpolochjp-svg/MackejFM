const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const h=fs.readFileSync('Frydek-Mistek.html','utf8');
const data=JSON.parse(JSON.parse(fs.readFileSync('fm-data/world.js','utf8').split('JSON.parse(')[1].split(');')[0]));
const fn=name=>{
  const i=h.indexOf('\nfunction '+name+'(');
  assert(i>0);
  return h.slice(i,h.indexOf('\n}',i)+2);
};
const ctx={data,atob};
vm.runInNewContext(`
const {width:W,depth:D,cols,rows,buildings}=data,terrainGrid=480;
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const terrain=raster(data.ground),ground=(x,z)=>sample(terrain,x,z);
const localPublicTieGround=(x,z,y)=>y,zamFineCell=()=>false;
const STAR_TIE_STATE=null,BRUZ_TIE_STATE=null;
`+['raster','sample','groundMeshRaw','groundMesh','squareEntryGround'].map(fn).join('\n'),ctx);
// Independent pavement probes along the two house rows (outside the downhill corridor).
const probes={37:[1176,1050.6],26:[1181.7,1065],25:[1181,1076],24:[1180.6,1084],22:[1180.3,1092],1248:[1181,1118.5],1249:[1173,1117],1250:[1164,1115],1251:[1155,1113.5],
1253:[1147,1112],1254:[1139,1110.5],1255:[1131,1109.5],1256:[1124,1108],1257:[1116,1106.5],
1258:[1108,1105.5],1259:[1099,1104],1260:[1089,1102],1262:[1078,1096.5],1263:[1070,1093.5],
38:[1168,1049.5],41:[1158,1048.5],42:[1150,1047.5],43:[1142,1046.5],44:[1135,1045.5],
45:[1127,1044.5],46:[1118,1043.5],47:[1108,1042.5],48:[1099,1041.5],49:[1092,1040.5],51:[1085,1039.5]};
// Street opening heights read from the source door, frame and glass materials.
const openings={22:.69,24:.87,25:.86,26:.31,37:1.16,38:1.15,41:1.21,
 42:.07,43:.13,44:.05,45:.03,46:.01,47:.04,48:.19,49:-.03,51:-.03,
 1248:.07,1249:.09,1250:.11,1251:.09,1253:.05,1254:.1,1255:.01,
 1256:.04,1257:.14,1258:.1,1259:.13,1260:.13,1262:.06,1263:.17};
const seen=new Set();
for(const file of fs.readdirSync('fm-data').filter(f=>/^square-block-\d+\.js$/.test(f))){
 const models=JSON.parse(fs.readFileSync('fm-data/'+file,'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
 for(const m of models){
  const y=ctx.squareEntryGround(m.x,m.z,m),number=m.name.match(/^Zámecké nám\. (\d+)/)?.[1];
  if(!number){assert.equal(y,ctx.groundMesh(m.x,m.z));continue;}
  if(number==='1264'){assert(Math.abs(y-.18-ctx.groundMesh(1045.6,1052.1)-.019)<1e-6);continue;}
  if(!probes[number])continue;
  const [x,z]=probes[number],buf=Buffer.from(m.p,'base64');
  const vertices=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4);
  let nearest=Infinity,low=Infinity,high=-Infinity;
  for(let i=0;i<vertices.length;i+=3){
    const px=m.x+vertices[i],pz=m.z+vertices[i+2];
    if(Math.hypot(px-x,pz-z)>7)continue;
    const dy=Math.abs(vertices[i+1]-openings[number]);
    nearest=Math.min(nearest,dy);
    if(dy>.011)continue;
    const clearance=y+vertices[i+1]-ctx.groundMesh(px,pz)-.019;
    low=Math.min(low,clearance);high=Math.max(high,clearance);
  }
  assert(nearest<.011&&low>=-.02&&high<.52,m.name+' '+low+'…'+high);
  const step=y+openings[number]-ctx.groundMesh(x,z)-.019;
  assert(step>=-.04&&step<.32,m.name+' '+step);
  seen.add(number);
 }
}
assert.equal(seen.size,Object.keys(probes).length);
// Both texture paths must reach the shopfronts at street level.
const start=h.indexOf('const ZAM_SURF={');
const paving=vm.runInNewContext(h.slice(start,h.indexOf('\n};',start)+3)+'\nZAM_SURF');
vm.runInNewContext(fn('contains'),ctx);
for(const [number,[x,z]] of Object.entries(probes)){
 const band=number>=1248?'south':number<37?'east':'north';
 assert(ctx.contains(x,z,paving[band]),'unpaved frontage '+number);
}
