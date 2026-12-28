const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('Frydek-Mistek.html','utf8');
function part(first,last){
  const a=html.indexOf(first),b=html.indexOf(last,a);
  assert(a>0&&b>a);
  return html.slice(a,b);
}
const {createCanvas}=require('@napi-rs/canvas');
const ctx={console,document:{createElement:()=>createCanvas(1,1)}};
vm.runInNewContext('{'+part('const t="160"','\n{\nconst $ =')+'\nthis.THREE=THREE;}',ctx);
vm.runInNewContext(part('function cityCanopy(','function cityTreeShade(')+
  part('function rng(seed)','const rand=rng(479001);')+
  part('function citySurfaceMap(','function outerWaterMaterial('),ctx);
for(const detail of [0,1]){
  const geo=ctx.cityCanopy(detail);
  for(const key of ['normal','position','uv','color']){
    const attr=geo.attributes[key];
    assert.equal(attr.count,detail?240:60);
    assert(attr.array.every(Number.isFinite));
  }
  assert(geo.boundingSphere.radius<1.5);
}
const map=ctx.citySurfaceMap();
assert.equal(map,ctx.citySurfaceMap());
assert(map.generateMipmaps);
ctx.POL={uFinish:{value:.68},uSky:{},uSunDir:{},uNight:{}};
for(const kind of ['land','walk','asphalt']){
  const mat=new ctx.THREE.MeshLambertMaterial();
  mat.onBeforeCompile=s=>{s.preserved=true;};
  ctx.citySurface(mat,kind);
  const shader={vertexShader:'#include <begin_vertex>',fragmentShader:'#include <color_fragment>\n#include <normal_fragment_maps>\n#include <opaque_fragment>',uniforms:{}};
  mat.onBeforeCompile(shader);
  assert(shader.preserved);
  assert(shader.vertexShader.includes('fmGroundPoint='));
  assert(shader.fragmentShader.includes('texture2D(fmAggregate'));
  assert.equal(shader.uniforms.fmAggregate.value,map);
  if(kind==='land'){
    assert(!shader.fragmentShader.includes('fmCoverage'));
    assert(!shader.uniforms.fmFinish);
  }else{
    assert.equal(shader.uniforms.fmFinish,ctx.POL.uFinish);
    assert.equal(shader.uniforms.fmSolar,ctx.POL.uSunDir);
    assert.equal(shader.uniforms.fmHaze,ctx.POL.uSky);
    assert(shader.fragmentShader.indexOf('float fmCoverage=0.')<shader.fragmentShader.indexOf('fmCoverage=fmFinish'));
    assert(shader.fragmentShader.includes('if(fmCoverage>.001)'));
    assert.equal(shader.fragmentShader.match(/texture2D\(fmAggregate/g).length,2);
  }
}
const image=createCanvas(80,80),g=image.getContext('2d');
g.fillStyle='white';g.fillRect(0,0,80,80);
ctx.mkGroundOverlay={};
ctx.outerLandTexture={shade:{map:{image},x0:10,z0:20,sx:2,sz:2}};
const transforms=new Float32Array(32);
transforms[5]=8;transforms[12]=30;transforms[14]=40;
transforms[28]=20;transforms[30]=30;
ctx.OUTER_CULL=[{tree:'trunk',o:{count:2,instanceMatrix:{array:transforms}}}];
vm.runInNewContext(part('function cityTreeShade(','function polishCityTrees(')+'cityTreeShade();',ctx);
const red=(x,z)=>g.getImageData(x,z,1,1).data[0];
assert(red(40,40)<red(44,40));
assert.equal(red(20,20),255);
assert.equal(red(50,40),255);
const stem=ctx.cityTrunk();
assert.equal(stem.attributes.position.count,84);
assert(stem.attributes.normal.array.every(Number.isFinite));
ctx.squareFoliageMaterial=()=>new ctx.THREE.MeshLambertMaterial({map:new ctx.THREE.Texture(createCanvas(256,256))});
const leaves=ctx.cityLeafMaterial();
assert.equal(leaves.map.image.width,512);
assert(leaves.alphaTest>0);
const alpha=leaves.map.image.getContext('2d').getImageData(256,0,256,256).data.filter((_,i)=>i%4===3);
assert(alpha.some(a=>a===0)&&alpha.some(a=>a===255));
