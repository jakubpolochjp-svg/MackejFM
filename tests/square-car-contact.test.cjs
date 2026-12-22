const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(require.resolve('../Frydek-Mistek.html'), 'utf8');
const ctx = vm.createContext({console, window:{},atob});
const start = html.indexOf('const t="160"');
const end = html.indexOf('\n{\nconst $ =', start);
vm.runInContext('{'+html.slice(start,end)+'\nwindow.THREE=THREE;}',ctx);
const T=ctx.window.THREE;
const state={mode:false},sun={castShadow:false},camera={position:{x:1128,z:1076}};
const scene=new T.Group();
let samples=0;
const height=(x,z)=>42+.02*(x-1128)-.01*(z-1076);
const car=(x,z)=>{
  const mesh=new T.Group(), pad=new T.Mesh();
  pad.name='garage-contact';
  mesh.add(pad);
  return {x,z,level:height(x,z),yaw:Math.PI/2,mesh};
};
const cars=new Map([['a',car(1128,1076)],['b',car(1131,1082)]]);
const spec={length:2.3,width:.9};
Object.assign(ctx,{THREE:T,state,sun,camera,scene,parkedFleet:cars,
  GARAGE174:['a','b'],fleet:{a:spec,b:spec},groundMesh(x,z){samples++;return height(x,z);}});
function section(a,b){
  const i=html.indexOf(a),j=html.indexOf(b,i);
  assert(i>=0 && j>i);
  return html.slice(i,j);
}
vm.runInContext(section('function contains(x,z,ring)','function solid(')+
  section('const ZAM_SURF=', '// Courtyard-to-street')+
  section('function squareCarContacts()', 'function carSkidInit()'), ctx);
const tick=ctx.squareCarContacts();
tick();
assert.equal(scene.children.length,1);
const pad=kind=>cars.get(kind).mesh.children[0];
assert(!pad('a').visible && !pad('b').visible);
const [mesh]=scene.children;
const {position,color}=mesh.geometry.attributes;
assert(mesh.visible && color.itemSize===4);
assert.equal(mesh.geometry.drawRange.count,2*8*8*6);
for(let i=0;i<position.count;i++){
  assert(Math.abs(position.getY(i)-height(position.getX(i),position.getZ(i))-.035)<.00001);
  if(i%9===0||i%9===8)assert.equal(color.getW(i),0);
}
assert(color.getW(40)>.5);
samples=0;
tick();
assert.equal(samples,2);
cars.get('a').x++;
tick();
assert.equal(position.getX(40),1129);
cars.get('a').mesh.visible=false;
tick();
assert.equal(position.getX(40),1131);
assert(pad('a').visible && !pad('b').visible);
assert.equal(mesh.geometry.drawRange.count,8*8*6);
sun.castShadow=true;
tick();
assert(!mesh.visible);
assert(pad('b').visible);
sun.castShadow=false;
tick();
assert(!pad('b').visible);
camera.position.x=1500;
tick();
assert(!mesh.visible && pad('b').visible);
camera.position.x=1128;
cars.get('b').level+=2;
tick();
assert(!mesh.visible);
cars.get('b').level-=2;
cars.get('b').x=1000;
tick();
assert(!mesh.visible);
for(const [x,y,z] of [[1,.2,3],[-1,-.3,1],[0,.1,-2],[-2,0,0]]){
  const mark=new T.Object3D();
  ctx.alignTyreMark(mark,x,y,z,Math.hypot(x,z));
  const delta=new T.Vector3(x,y,z);
  assert(new T.Vector3(0,0,1).applyQuaternion(mark.quaternion).distanceTo(delta.clone().normalize())<1e-6);
  assert(Math.abs(mark.scale.z-delta.length()-.04)<1e-6);
}
