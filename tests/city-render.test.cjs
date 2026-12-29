const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(require.resolve('../Frydek-Mistek.html'),'utf8');
function section(a,b){
  const i=html.indexOf(a),j=html.indexOf(b,i);
  assert(i>=0&&j>i);
  return html.slice(i,j);
}
const ctx=vm.createContext({window:{},console});
vm.runInContext('{'+section('const t="160"','\n{\nconst $ =')+'window.THREE=THREE;}',ctx);
const T=ctx.window.THREE;
const car={mesh:new T.Group(),parkLOD:{parts:[new T.Group()],proxy:new T.Group()}};
car.parkLOD.proxy.visible=false;
Object.assign(ctx,{THREE:T,parkedFleet:new Map([['brok',car]]),state:{driving:false},vehicle:car,SHC:{},scene:new T.Scene()});
vm.runInContext(section('function parkedDetail(','function outerCull(')+
  section('function cityDepthBin(','renderer.setOpaqueSort')+
  section('function fmChunkBig()','let P231='),ctx);
for(const [x,far] of [[35,false],[41,true],[35,true],[31,false],[50,true]]){
  ctx.parkedDetail(new T.Vector3(x,0,0));
  assert.equal(car.parkLOD.proxy.visible,far);
  assert.equal(car.parkLOD.parts[0].visible,!far);
}
ctx.state.driving=true;
ctx.parkedDetail(new T.Vector3(100,0,0));
assert(!car.parkLOD.proxy.visible&&car.parkLOD.parts[0].visible);
const item=(z,id,renderOrder=0,userData={})=>({object:{userData},material:{id},z,id,renderOrder,groupOrder:0});
assert.deepEqual([item(.8,2),item(.99,1),item(.2,3,10000),item(.1,4,0,{fmLand:true})]
 .sort(ctx.cityOpaqueOrder).map(x=>x.id),[2,1,4,3]);
const m=new T.Mesh(new T.PlaneGeometry(400,200,100,50),new T.MeshBasicMaterial());
m.userData.tag='oldchunk';
ctx.scene.add(m);
assert(ctx.fmChunkBig()>1);
assert.equal(ctx.fmChunkBig(),0);
const indices=[];
for(const child of m.children){
  const g=child.geometry;
  assert.equal(g.attributes.position,m.geometry.attributes.position);
  for(const i of g.index.array){
    indices.push(i);
    assert(g.boundingBox.containsPoint(new T.Vector3().fromBufferAttribute(g.attributes.position,i)));
  }
}
assert.deepEqual(indices.sort((a,b)=>a-b),Array.from(m.geometry.index.array).sort((a,b)=>a-b));
