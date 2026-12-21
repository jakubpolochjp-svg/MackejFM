const assert=require('node:assert/strict'),fs=require('fs'),vm=require('vm');
const api=require('../fm-data/render-pilot.js');
const html=fs.readFileSync(require('path').join(__dirname,'../Frydek-Mistek.html'),'utf8');
const code=html.slice(html.indexOf('const FM_PILOT=(()=>{'),html.indexOf('function polishSetQuality(q,silent){'))+'\nwindow.pilot=FM_PILOT;';
function run(href){
 class Color{constructor(v){this.v=v;this.r=this.g=this.b=1;}lerp(c,t){this.last=[c.v,t];return this;}}
 const el={};const $=id=>el[id]??=( {hidden:true,setAttribute(k,v){this[k]=v;}} );
 let ratio=.85,resize=0;
 const ctx={FMRenderPilot:api,location:{href},localStorage:{getItem(){return null},setItem(){}},THREE:{Color},window:{},document:{hidden:false,addEventListener(){}},$: $,devicePixelRatio:1,POL:{quality:0,ready:true},state:{active:true,mode:false},
 sun:{color:new Color('orig'),intensity:3},hemisphere:{color:new Color('orig'),intensity:1},sky:{material:{uniforms:{top:{value:new Color('orig')},horizon:{value:new Color('orig')}}}},lighting:{night:0,importedFacade:{uniforms:{fmDay:{value:new Color('white')}}}},renderer:{getPixelRatio:()=>ratio,setPixelRatio(v){ratio=v;resize++},info:{render:{calls:10,triangles:100}}}};
 vm.runInNewContext(code,ctx);const p=ctx.window.pilot;p.wire();
 return {ctx,p,el,get ratio(){return ratio},get resize(){return resize}};
}
let x=run('file:///Frydek-Mistek.html#pilot=0');x.p.grade();assert.equal(x.ctx.sun.intensity,3);assert.equal(x.ctx.hemisphere.intensity,1);
for(let i=0;i<200;i++)x.p.tick(.05);assert.equal(x.resize,0);
x=run('file:///Frydek-Mistek.html');x.p.grade();assert.ok(x.ctx.sun.intensity>3);assert.ok(x.ctx.hemisphere.intensity<1);
for(let i=0;i<120;i++)x.p.tick(.05);assert.ok(x.ratio<.85);assert.ok(x.resize>0);
x.el.fmPilot.onclick();assert.equal(x.ratio,.85);assert.equal(x.ctx.window.FM_RENDER_STATUS().adaptive,false);
x.el.fmFilm.onclick();assert.equal(x.ctx.window.FM_RENDER_STATUS().film,false);
x.ctx.sun.intensity=3;x.p.grade();assert.equal(x.ctx.sun.intensity,3);
console.log('PASS: mocked real HTML controller, pilot=0, automatic ratio, restore, toggle, diagnostics');
