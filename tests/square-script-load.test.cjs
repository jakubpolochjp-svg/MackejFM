const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8'),ctx=vm.createContext({window:{FM_DATA:{}},location:{hash:''}});
const scripts=[...html.matchAll(/src="(fm-data\/square-block-\d\d\.js)\?v=prahy2"/g)].map(m=>m[1]);assert.equal(scripts.length,12);
for(const f of scripts)vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),ctx,{filename:f});
const start=html.indexOf('[...(window.FM_DATA.squareBlock01'),end=html.indexOf(',squareEntryGround,',start);assert.ok(start>0&&end>start);
ctx.FM_ZAMECKA_ACTIVE=new Map();
const selection=html.slice(start,end);const registry=JSON.parse(fs.readFileSync(path.join(root,'tools/square-import-registry.json'),'utf8'));
const expected=Object.values(registry.models);assert.equal(expected.length,132);
for(let stage=1;stage<=12;stage++){
 ctx.location.hash=stage===12?'':'#squareblock='+stage;
 const list=vm.runInContext(selection,ctx);assert.equal(list.length,expected.filter(x=>x.block<=stage).length);
 assert.equal(new Set(list.map(m=>m.id)).size,list.length);
 for(const m of list)assert.ok(expected.some(x=>x.id===m.id&&x.block<=stage));
}
const progress=JSON.parse(fs.readFileSync(path.join(root,'MAP_PROGRESS.json'),'utf8'));console.log('PASS actual HTML script assignment/order and fallback selections 1–12; unique 132 IDs');

vm.runInContext(fs.readFileSync(path.join(root,'fm-data/zamecka-lod.js'),'utf8'),ctx);
for (const {id} of Object.values(ctx.window.FM_DATA.zameckaLod)) ctx.FM_ZAMECKA_ACTIVE.set(id,true);
const uploaded=vm.runInContext(selection,ctx);
assert.equal(uploaded.length,128);
assert.deepEqual(new Set([...uploaded.map(m=>m.id),...ctx.FM_ZAMECKA_ACTIVE.keys()]),
                 new Set(expected.map(m=>m.id)));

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
assert(prepareAt>0&&hotelAt>prepareAt&&hotelAt<html.indexOf('for(const building of buildings)roofModel(building);'));
assert.equal(html.split('try{mkAfrika();}').length,2);
