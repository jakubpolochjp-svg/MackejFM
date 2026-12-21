const fs=require('fs'),assert=require('assert'),vm=require('vm'),{createCanvas,loadImage}=require('@napi-rs/canvas');
const h=fs.readFileSync(require('path').join(__dirname,'../Frydek-Mistek.html'),'utf8'),slice=(a,b)=>h.slice(h.indexOf(a),h.indexOf(b,h.indexOf(a)+1));
const world=JSON.parse(JSON.parse(fs.readFileSync(require('path').join(__dirname,'../fm-data/world.js'),'utf8').split('JSON.parse(')[1].split(');')[0]));
const ctx={console,document:{createElement:()=>createCanvas(1,1)},renderer:{capabilities:{getMaxAnisotropy:()=>1}},trees:world.trees,location:{hash:''},atob};ctx.window=ctx;vm.createContext(ctx);
vm.runInContext('{'+slice('const t="160"','\n{\nconst $ =')+'\nwindow.THREE=THREE;}',ctx);
vm.runInContext(slice('function rng(seed)','const rand=rng(479001);')+slice('function texture(img','// perf (v40)')+slice('const TREE_ROOT_INSET=','\nconst curated=')+
`\nconst scene=new THREE.Scene(),start=[1151.65,1069.46],OUTER_CULL=[],groundMesh=()=>0;let rand;
function test(hash){location.hash=hash;rand=rng(479001);scene.clear();OUTER_CULL.length=0;green();return scene.children.map(o=>({matrices:Array.from(o.instanceMatrix.array),colors:o.instanceColor?Array.from(o.instanceColor.array):[],triangles:(o.geometry.index?.count||o.geometry.attributes.position.count)/3,hasMap:!!o.material.map,role:o.userData.fmTree}));}
window.test=test;`,ctx);
const a=ctx.test(''),b=ctx.test('#squaregfx2=1');
assert.strictEqual(a.length,b.length);
for(let i=0;i<a.length;i++){assert.deepStrictEqual(a[i].matrices,b[i].matrices);assert.deepStrictEqual(a[i].colors,b[i].colors);assert.strictEqual(a[i].triangles,b[i].triangles);}
assert(!a.some(x=>x.hasMap));assert(b.some(x=>x.hasMap));
console.log('PASS tree instance matrices, tint, triangles, batch count unchanged; optional texture on',b.filter(x=>x.hasMap).length,'batches');
const {roofWeather}=require('../fm-data/square-block-runtime.js'),c=createCanvas(8,8),g=c.getContext('2d');g.fillStyle='rgba(100,50,30,0.5)';g.fillRect(0,0,8,8);
const base=g.getImageData(0,0,8,8).data,out=roofWeather(c,()=>createCanvas(1,1),0);assert(out.width===8&&out.height===8);const vals=out.getContext('2d').getImageData(0,0,8,8).data;for(let i=3;i<vals.length;i+=4)assert.strictEqual(vals[i],base[i]);assert(vals.some((v,i)=>i%4!==3&&v!==base[i]));console.log('PASS roof weathering dimensions and alpha preserved');
