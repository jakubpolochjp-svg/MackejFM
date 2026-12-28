// Injected into the local QA page only. Sample the game's own collision query.
window.squareRoute = {
  pose: null,
  scan() {
    const blocked = [];
    let samples = 0;
    for (let x=1080; x<=1165; x+=0.5) {
      const z=1054+(x-1080)*0.10;
      if (!accessible(x,z)) blocked.push([x,z]);
      samples++;
    }
    return {samples, blocked};
  },
  snapshot() {
    const far=[], near=[], mismatch=[];
    for (const [id, mesh] of [...FM_SQUARE_BLOCK, ...FM_ZAMECKA_ACTIVE]) {
      const lod=mesh.fmSquareLOD;
      if (!lod) continue;
      const center=lod.near.boundingSphere.center.clone().add(mesh.position);
      const distance=center.distanceTo(camera.position);
      (lod.active ? far : near).push(id);
      if (!mesh.parent || !OUTER_CULL.some(e=>e.o===mesh) || (lod.active ? distance<=[42,60,95][POL.quality] : distance>[55,78,120][POL.quality]) ||
          mesh.geometry!==(lod.active ? lod.far : lod.near)) mismatch.push(id);
    }
    return {near,far,mismatch,position:camera.position.toArray()};
  }
};

// Start a parked car at the east waypoint in this disposable QA session.
// Drive through the normal frame loop and brake after 25 m.
window.squareRoute.drive=()=>{
  chooseVehicle(parkedFleet.get('octestate'));
  const yaw=Math.atan2(-1,.1);
  Object.assign(vehicle,{x:1165,z:1062.5,yaw,vyaw:yaw,level:groundMesh(1165,1062.5),speed:0});
  syncVehicle();
  state.active=true;
  state.driving=true;
  state.mode=false;
  chaseReady=false;
  keys.add('KeyW');
  const start=vehicle.driven,steps=[];
  const deadline=performance.now()+150000;
  function sample(){
    steps.push({x:vehicle.x,z:vehicle.z,speed:vehicle.speed,height:vehicle.level});
    const braking=vehicle.x<1140;
    if(braking)keys.delete('KeyW');
    if(braking&&vehicle.speed>.5)keys.add('KeyS');
    const stopped=braking&&Math.abs(vehicle.speed)<=.5;
    if(stopped||performance.now()>deadline){
      keys.clear();
      const batch=scene.getObjectByName('Zámecké náměstí – kontakt aut');
      const pad=vehicle.mesh.getObjectByName('garage-contact');
      const shadows={batch:batch?.visible,pad:pad?.visible,dynamic:sun.castShadow};
      window.squareRoute.result={kind:vehicle.kind,travel:vehicle.driven-start,steps,stopped,shadows,marks:SK.n};
      return;
    }
    requestAnimationFrame(sample);
  }
  sample();
};

// QA only. Attribute the visible main pass to geometry and instance groups.
window.squareRoute.draws=()=>{
  const list=renderer.renderLists.get(scene,0),rows=new Map();
  for(const item of [...list.opaque,...list.transparent,...list.transmissive]){
    const {object:o,geometry:g,group}=item;
    if(!o.isMesh)continue;
    const available=g.index?.count??g.attributes.position.count;
    const lo=Math.max(group?.start??0,g.drawRange.start);
    const hi=Math.min(available,group?group.start+group.count:Infinity,g.drawRange.start+g.drawRange.count);
    const triangles=Math.max(0,hi-lo)/3*(o.isInstancedMesh?o.count:1);
    const name=o.userData.fmTree||o.userData.tag||o.name||item.material.name||g.type;
    const row=rows.get(name)||{name,triangles:0,calls:0,largest:0};
    row.triangles+=triangles;row.calls++;
    row.largest=Math.max(row.largest,triangles);
    rows.set(name,row);
  }
  return [...rows.values()].sort((a,b)=>b.triangles-a.triangles).slice(0,20);
};

// Walk from the courtyard through the imported portal and check the former blind arch.
window.squareRoute.gate=()=>{
  const blocked=[];
  for(let i=0;i<=60;i++){
    const x=1038+i*.25,z=1052.84+(x-1050.8)*.158;
    if(!accessible(x,z))blocked.push([x,z]);
  }
  return {blocked,oldOpening:accessible(1049,1057.6)};
};

// Compare both update paths on the same live scene, between animation frames.
window.squareRoute.matrices=()=>{
  const nodes=[],mismatch=[];
  scene.updateMatrixWorld();
  scene.traverse(o=>nodes.push(o));
  const snapshot=nodes.map(o=>o.matrixWorld.clone());
  scene.updateMatrixWorld(true);
  nodes.forEach((o,i)=>{if(!o.matrixWorld.equals(snapshot[i]))mismatch.push(o.id);});
  const proto=THREE.Matrix4.prototype,original=proto.multiplyMatrices;
  let count=0,saved;
  try{
    proto.multiplyMatrices=function(a,b){count++;return original.call(this,a,b);};
    scene.updateMatrixWorld(true);
    const all=count;
    count=0;
    scene.updateMatrixWorld();
    saved=all-count;
  }finally{proto.multiplyMatrices=original;}
  const times=[[],[]];
  for(let i=0;i<24;i++){
    const t=performance.now();
    for(let n=0;n<4;n++)scene.updateMatrixWorld(!!(i%2));
    times[i%2].push((performance.now()-t)/4);
  }
  const [incrementalMs,fullMs]=times.map(a=>a.sort((x,y)=>x-y)[6]);
  return {nodes:nodes.length,mismatch,saved,incrementalMs,fullMs};
};

// Disposable browser profile only. Run after the last camera capture.
window.squareRoute.trauma=async car=>{
  MS.money=640;MS.dead=false;MS.active=null;
  state.driving=car;
  if(car)vehicle.speed=12;
  msDie(car?'car':'foot');
  msDie('duplicate');
  await new Promise(resolve=>setTimeout(resolve,1900));
  return {x:state.x,z:state.z,hp:MS.hp,money:MS.money,dead:MS.dead,driving:state.driving,
    free:accessible(state.x,state.z),wing:hospitalNearest(state)?.[0],doors:[...hospitalLabels.keys()]};
};
