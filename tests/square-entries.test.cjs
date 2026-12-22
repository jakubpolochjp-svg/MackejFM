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
const seen=new Set();
for(const file of fs.readdirSync('fm-data').filter(f=>/^square-block-\d+\.js$/.test(f))){
 const models=JSON.parse(fs.readFileSync('fm-data/'+file,'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
 for(const m of models){
  const y=ctx.squareEntryGround(m.x,m.z,m),number=m.name.match(/^Zámecké nám\. (\d+)/)?.[1];
  if(!number){assert.equal(y,ctx.groundMesh(m.x,m.z));continue;}
  if(number==='1264'){assert(Math.abs(y-.18-ctx.groundMesh(1045.6,1052.1)-.019)<1e-6);continue;}
  if(!probes[number])continue;
  const step=y-ctx.groundMesh(...probes[number])-.019;
  assert(step>=-.04&&step<.32,m.name+' '+step);
  seen.add(number);
 }
}
assert.equal(seen.size,Object.keys(probes).length);
