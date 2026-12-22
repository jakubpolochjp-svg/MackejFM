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
      if (!mesh.parent || !OUTER_CULL.some(e=>e.o===mesh) || (lod.active ? distance<=[58,80,135][POL.quality] : distance>[75,100,160][POL.quality]) ||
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
