const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(require('node:path').join(__dirname,'../Frydek-Mistek.html'),'utf8');
function section(start,end){
  const a=html.indexOf(start),b=html.indexOf(end,a);
  assert(a>=0&&b>a);
  return html.slice(a,b);
}
const ctx={window:{},console};
vm.runInNewContext('{'+section('const t="160"','\n{\nconst $ =')+'\nwindow.THREE=THREE;}',ctx);
const T=ctx.window.THREE,scene=new T.Scene(),OUTER_CULL=[];
Object.assign(ctx,{THREE:T,scene,OUTER_CULL});
vm.runInNewContext(section('function streetInstanceTiles(','function buildStreetPlanting(')+
  section('const signalMaterials=[','function addCitySignal('),ctx);
const geo=new T.IcosahedronGeometry(1,1),mat=new T.MeshLambertMaterial();
const src=new T.InstancedMesh(geo,mat,6),obj=new T.Object3D();
const locations=[-1,241,0,8,239,850];
function instance(m,i){
  const color=new T.Color();
  m.getMatrixAt(i,obj.matrix);m.getColorAt(i,color);
  return [...obj.matrix.elements,...color.toArray()].join();
}
const expected=[];
for(const [i,x] of locations.entries()){
  obj.position.set(x,i,2);obj.rotation.y=i;obj.scale.set(i+1,1,1);
  obj.updateMatrix();src.setMatrixAt(i,obj.matrix);
  src.setColorAt(i,new T.Color(i/6,.5,.25));
  expected.push(instance(src,i));
}
ctx.streetInstanceTiles(src);
assert.equal(OUTER_CULL.length,4);
const actual=[];
for(const {o,c,r} of OUTER_CULL){
  assert.equal(o.geometry,geo);assert.equal(o.material,mat);
  for(let i=0;i<o.count;i++){
    actual.push(instance(o,i));
    const point=new T.Vector3().setFromMatrixPosition(obj.matrix);
    assert(point.distanceTo(c)<r);
  }
}
assert.deepEqual(actual.sort(),expected.sort());
ctx.streetInstanceTiles(new T.InstancedMesh(geo,mat,0));
assert.equal(OUTER_CULL.length,4);
const bulbs=Array.from({length:6},(_,i)=>ctx.signalBulb(0,i,2,3));
const batch=scene.children.at(-1);
for(const i of [1,3,1,5,0,2,4,1,3,0,1,2,4,5]){
  bulbs[i].visible=!bulbs[i].visible;
  bulbs[i].visible=bulbs[i].visible;
  const live=[];
  for(let j=0;j<batch.count;j++){
    batch.getMatrixAt(j,obj.matrix);live.push(obj.matrix.elements[12]);
  }
  assert.deepEqual(live.sort(),bulbs.flatMap((b,k)=>b.visible?[k]:[]));
}
assert.equal(batch.count,6);
