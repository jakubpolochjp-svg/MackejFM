const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8'),ctx=vm.createContext({window:{FM_DATA:{}},location:{hash:''}});
const rt=require('../fm-data/square-block-runtime.js');
const scripts=[...html.matchAll(/src="(fm-data\/square-block-\d\d\.js)\?v=prahy2"/g)].map(m=>m[1]);
const registry=JSON.parse(fs.readFileSync(path.join(root,'tools/square-import-registry.json'),'utf8'));
const expected=Object.values(registry.models),maxBlock=Math.max(...expected.map(m=>m.block));
assert.equal(scripts.length,maxBlock);
assert.equal(new Set(scripts).size,scripts.length);
assert.ok(html.includes('window.FMSquareBlock.selectModels(window.FM_DATA,location.hash,FM_ZAMECKA_ACTIVE),squareEntryGround'));
assert.ok(html.includes('window.FMSquareBlock.selectLodData(window.FM_DATA)'));
for(const f of scripts)vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),ctx,{filename:f});
const active=new Map(),data=ctx.window.FM_DATA;
for(let stage=0;stage<=maxBlock;stage++){
 const list=rt.selectModels(data,stage===maxBlock?'':'#squareblock='+stage,active);
 assert.equal(list.length,expected.filter(x=>x.block<=stage).length);
 assert.equal(new Set(list.map(m=>m.id)).size,list.length);
 for(const m of list)assert.ok(expected.some(x=>x.id===m.id&&x.block<=stage));
}
assert.equal(rt.selectModels(data,'#squareblock=12',active).length,132);
const progress=JSON.parse(fs.readFileSync(path.join(root,'MAP_PROGRESS.json'),'utf8'));
assert.equal(progress.integratedTotal,expected.length);
const lodscripts=[...html.matchAll(/src="(fm-data\/square-block-lod(?:-\d\d)?\.js)\?v=prahy2"/g)].map(m=>m[1]);
for(const f of lodscripts)vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),ctx,{filename:f});
assert.deepEqual(new Set(Object.keys(rt.selectLodData(data))),new Set(expected.map(m=>m.id)));
console.log('PASS actual HTML script assignment/order and fallback selections; unique '+expected.length+' IDs and LODs');
vm.runInContext(fs.readFileSync(path.join(root,'fm-data/zamecka-lod.js'),'utf8'),ctx);
for (const {id} of Object.values(data.zameckaLod)) active.set(id,true);
const uploaded=rt.selectModels(data,'',active);
assert.equal(uploaded.length,expected.length-active.size);
assert.deepEqual(new Set([...uploaded.map(m=>m.id),...active.keys()]),new Set(expected.map(m=>m.id)));

// Hotel Afrika and INVA are intercepted by mkFilterBuildings before roofModel.
const pair=['BU.29274595','BU.29274594'];
const registered=[],colliders=[],cull=[];
const local={
 MK:{rebuilt:new Map(pair.map(id=>[id,[id,'',[[[1,2],[2,3],[3,4]]]]]))},
 FM_SQUARE_BLOCK:new Map(pair.map(id=>[id,{id,geometry:{boundingSphere:{center:{clone:()=>({add:()=>0})},radius:10}}}])),
 FM_SQUARE_RINGS:new Set(),scene:{add:m=>registered.push(m.id)},OUTER_CULL:cull,
 indexBuilding:b=>colliders.push(b[0])
};
const fn=name=>{const i=html.indexOf('function '+name+'(');return html.slice(i,html.indexOf('\n}',i)+2);};
vm.runInNewContext(fn('attachCityModel')+'\n'+fn('mkAfrika')+'\nmkAfrika();',local);
assert.deepEqual(registered,pair);
assert.deepEqual(cull.map(x=>x.o.id),pair);
assert.deepEqual(colliders,['MK.INVA463','MK.AFRIKA462']);
const prepareAt=html.indexOf('FM_SQUARE_BLOCK=await window.FMSquareBlock.prepare(');
const hotelAt=html.indexOf('try{mkAfrika();}');
assert(prepareAt>0&&hotelAt>prepareAt&&hotelAt<html.indexOf('for(const building of buildings)cityCapture(building[0],()=>roofModel(building));'));
assert.equal(html.split('try{mkAfrika();}').length,2);
