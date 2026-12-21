const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=path.join(__dirname,'..'),html=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8'),ctx=vm.createContext({window:{FM_DATA:{}},location:{hash:''}});
const scripts=[...html.matchAll(/src="(fm-data\/square-block-\d\d\.js)"/g)].map(m=>m[1]);assert.equal(scripts.length,11);
for(const f of scripts)vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),ctx,{filename:f});
const start=html.indexOf('[...(window.FM_DATA.squareBlock01'),end=html.indexOf('],groundMesh',start)+1;assert.ok(start>0&&end>start);
const selection=html.slice(start,end);const registry=JSON.parse(fs.readFileSync(path.join(root,'tools/square-import-registry.json'),'utf8'));
const expected=Object.values(registry.models);assert.equal(expected.length,70);
for(let stage=1;stage<=11;stage++){
 ctx.location.hash=stage===11?'':'#squareblock='+stage;
 const list=vm.runInContext(selection,ctx);assert.equal(list.length,expected.filter(x=>x.block<=stage).length);
 assert.equal(new Set(list.map(m=>m.id)).size,list.length);
 for(const m of list)assert.ok(expected.some(x=>x.id===m.id&&x.block<=stage));
}
const progress=JSON.parse(fs.readFileSync(path.join(root,'MAP_PROGRESS.json'),'utf8'));console.log('PASS actual HTML script assignment/order and fallback selections 1–11; unique 70 IDs');
