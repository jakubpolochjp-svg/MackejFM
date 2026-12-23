const assert=require('node:assert/strict');
const {createCanvas}=require('@napi-rs/canvas');
const html=require('node:fs').readFileSync(require.resolve('../Frydek-Mistek.html'),'utf8');
function section(start,end){
  const a=html.indexOf(start),b=html.indexOf(end,a);
  assert(a>=0&&b>a);
  return html.slice(a,b);
}
const {tile,mask}=new Function(
  section('function rng(seed)', 'const rand=rng(479001)')+
  section('const ZAM_SURF=', '\n};')+'\n};\n'+
  section('function zamStoneTile(', 'function zamPavingMaterial(')+
  'return {tile:zamStoneTile,mask:zamPavingMask}')();
const pixels=()=>tile(createCanvas(1,1)).getContext('2d').getImageData(0,0,512,512).data;
const stones=pixels();
assert.deepEqual(pixels(),stones);
let light=0,bevels=0,sum=0;
for(let i=0;i<stones.length;i+=4){
  assert.equal(stones[i+3],255);
  if(stones[i]>145)light++;
  if(Math.abs(stones[i+1]-128)>15||Math.abs(stones[i+2]-128)>15)bevels++;
  sum+=stones[i];
}
assert(light>40000&&bevels>40000);
assert(Math.abs(sum/(512*512)-128)<10,'mipmap average should preserve distant brightness');
const ctx=mask(createCanvas(1,1),1034,984,251,145,[[1125,1074]]).getContext('2d');
const sample=(x,z)=>Array.from(ctx.getImageData((x-1034)*512/251,(z-984)*320/145,1,1).data);
assert.deepEqual(sample(1060,1078),[0,0,0,255]); // castle lawn
assert.deepEqual(sample(1100,1045),[0,255,0,255]); // frontage
assert.deepEqual(sample(1150,1070),[255,0,0,255]); // open paving
assert(sample(1125,1074)[2]>sample(1131,1074)[2]);
assert(sample(1131,1074)[2]>sample(1137,1074)[2]);
