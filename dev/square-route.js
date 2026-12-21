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
      if (!mesh.parent || !OUTER_CULL.some(e=>e.o===mesh) || (lod.active ? distance<=135 : distance>160) ||
          mesh.geometry!==(lod.active ? lod.far : lod.near)) mismatch.push(id);
    }
    return {near,far,mismatch,position:camera.position.toArray()};
  }
};
