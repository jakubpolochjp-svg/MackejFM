window.dumpCity=()=>{
const heights=[];
for(let z=702;z<=1278;z++)for(let x=936;x<=1832;x++)heights.push(+groundMesh(x,z).toFixed(3));
const c=document.createElement('canvas');c.width=8192;c.height=5266;
const ctx=c.getContext('2d');ctx.scale(8192/896,5266/576);ctx.translate(-936,-702);
scene.traverse(o=>{if(o.userData.fmLand){o.geometry.computeBoundingBox();const box=o.geometry.boundingBox;ctx.drawImage(o.material.map.image,box.min.x,box.min.z,box.max.x-box.min.x,box.max.z-box.min.z)}});
for(const [s,...rect] of [['west',1003,899,188,167],['east',1179,941,109,187],['square',1034,984,251,145]])if(window.atlas[s])ctx.drawImage(window.atlas[s],...rect);
window.paving=c;
function dump(root,localSpace,skin=false){
 root.updateWorldMatrix(true,true);
 const inv=localSpace?root.matrixWorld.clone().invert():root.matrixWorld.clone().identity(),parts=[];
 root.traverse(o=>{
 if(!o.isMesh||(!o.visible&&!skin)||o.isInstancedMesh||o.name==='garage-contact'||(skin&&!o.isSkinnedMesh))return;
 let g=o.geometry,p=g.attributes.position,M=inv.clone().multiply(o.matrixWorld),pos=[],ix=g.index?Array.from(g.index.array):Array.from({length:p.count},(_,i)=>i);
 if(skin)o.skeleton.update();
 for(let i=0;i<p.count;i++){let v=new THREE.Vector3().fromBufferAttribute(p,i);if(skin)o.applyBoneTransform(i,v);v.applyMatrix4(M);pos.push(...v.toArray().map(a=>+a.toFixed(5)))}
 const mats=[].concat(o.material);
 parts.push({pos,ix,uv:g.attributes.uv&&Array.from(g.attributes.uv.array),rgb:g.attributes.color&&Array.from(g.attributes.color.array),groups:Array.isArray(o.material)?g.groups:[{start:0,count:ix.length,materialIndex:0}],colors:mats.map(m=>m.color?.toArray()||[.25,.25,.25]),name:o.name});
 });return parts;
}
const car=dump(parkedFleet.get('octestate').mesh,true);
const props=window.furniture.filter(o=>o.isObject3D).flatMap(o=>dump(o,false));
window.capture={heights,car,props,lamps:squareLanterns().map(([x,z])=>local(x,z)),trees:trees.filter(([x,z])=>x>935&&x<1833&&z>701&&z<1279)};
const hero=VC.player.hero,frames=[];
for(let i=0;i<34;i++){
 if(i)hero.update(.04,{speed:2.6,locoDistance:.104,armed:false,raised:false,melee:false,pitch:0});
 if(i===0||i>=21)frames.push(dump(VC.player.group,true,true));
}
window.capture.frames=frames;
return [props.length,car.length,frames[0].length,window.furniture.length,Object.keys(window.atlas)];
};
