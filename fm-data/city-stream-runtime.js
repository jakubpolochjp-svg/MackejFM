/* Spatially bounded, lazy detailed city asset loading. Existing map and
   collision geometry stay authoritative. Fallback is kept until textures,
   geometry and matching LOD are ready, and restored before unloading. */
(function(root){
  'use strict';
  const pending=new Map();
  function payload(name,encoded){
    const accept=pending.get(name);
    if(accept)accept(encoded);
  }
  function loadEncoded(cell,doc=root.document){
    return new Promise((resolve,reject)=>{
      const s=doc.createElement('script');
      let finished=false,received=false,value;
      const done=(error,data)=>{
        if(finished)return;finished=true;clearTimeout(timer);pending.delete(cell.name);s.remove();
        if(error)reject(error);else resolve(data);
      };
      if(pending.has(cell.name))return reject(Error('Duplicate city stream request'));
      pending.set(cell.name,b=>{if(typeof b==='string'){received=true;value=b;}});
      const timer=setTimeout(()=>done(Error('City asset timeout: '+cell.name)),25000);
      s.async=true;s.src=root.FM_CITY_STREAM_URLS?.[cell.file]||'fm-data/'+cell.file;
      s.onerror=()=>done(Error('City asset load failed: '+cell.name));
      s.onload=()=>received?done(null,value):done(Error('Missing city payload: '+cell.name));
      doc.head.appendChild(s);
    });
  }
  async function decodePayload(encoded){
    if(typeof DecompressionStream!=='function')throw Error('Gzip asset decompression unsupported');
    const data=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
    const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'));
    return JSON.parse(await new Response(stream).text());
  }
  function dispose(meshes){
    const geo=new Set(),mats=new Set(),maps=new Set();
    for(const mesh of meshes){
      if(mesh.geometry)geo.add(mesh.geometry);
      if(mesh.fmSquareLOD){geo.add(mesh.fmSquareLOD.near);geo.add(mesh.fmSquareLOD.far);}
      for(const mat of Array.isArray(mesh.material)?mesh.material:[mesh.material])if(mat){
        mats.add(mat);if(mat.map)maps.add(mat.map);
      }
    }
    for(const g of geo)g.dispose();
    for(const m of mats)m.dispose();
    for(const t of maps)t.dispose();
  }
  function create(catalog,hooks){
    const cells=new Map((catalog?.cells||[]).map(c=>[c.name,{...c,state:'idle',retry:0,meshes:new Map()}]));
    const targets=new Set((catalog?.targets||[]).map(t=>t.id)),active=new Map(),fallback=new Map();
    if(new Set([...cells.values()].flatMap(c=>c.ids)).size!==targets.size||
      [...cells.values()].flatMap(c=>c.ids).length!==targets.size)throw Error('Non-unique city catalog IDs');
    for(const c of cells.values())for(const id of c.ids)if(!targets.has(id))throw Error('Unknown city map ID');
    const enable=hooks.enabled!==false;
    let loading=0,last=0,desired=new Set();
    const isActive=id=>active.has(id);
    function registerFallback(id,obj){
      if(!targets.has(id)||!obj)return false;
      if(!fallback.has(id))fallback.set(id,new Set());
      fallback.get(id).add(obj);obj.userData.cityFallback=id;
      if(active.has(id))obj.visible=false;
      return true;
    }
    function setFallback(id,visible){
      for(const obj of fallback.get(id)||[])obj.visible=visible;
    }
    function unload(cell){
      if(cell.state!=='ready')return;
      // Restore fallback before removing the detailed asset. No empty frame.
      for(const [id,mesh] of cell.meshes){
        active.delete(id);setFallback(id,true);hooks.detach(mesh);
      }
      dispose(cell.meshes.values());cell.meshes.clear();cell.state='idle';
      hooks.invalidate?.();
    }
    async function load(cell){
      if(!enable||cell.state!=='idle')return;
      cell.state='loading';loading++;
      let models;
      try{
        const data=await (hooks.read?hooks.read(cell):loadEncoded(cell).then(decodePayload));
        const ids=data.models?.map(m=>m.id)||[];
        if(ids.length!==cell.ids.length||new Set(ids).size!==ids.length||
          cell.ids.some(id=>!ids.includes(id)||!data.lod?.[id]))throw Error('City payload IDs: '+cell.name);
        // Existing runtime validates indices, finite position, image decoding
        // and material groups before any fallback is hidden.
        models=await hooks.prepare(data);
        if(models.size!==ids.length||ids.some(id=>!models.get(id)?.fmSquareLOD))throw Error('City model or LOD incomplete: '+cell.name);
        if(!desired.has(cell.name)&&!hooks.testMode){dispose(models.values());cell.state='idle';return;}
        for(const [id,mesh] of models){
          if(active.has(id))throw Error('Duplicate active city target: '+id);
          hooks.attach(id,mesh);active.set(id,mesh);cell.meshes.set(id,mesh);setFallback(id,false);
        }
        cell.state='ready';cell.retry=0;hooks.invalidate?.();
      }catch(error){
        for(const [id,mesh] of cell.meshes){active.delete(id);setFallback(id,true);hooks.detach(mesh);}
        if(models)dispose(models.values());
        cell.meshes.clear();cell.state='idle';cell.retry=Date.now()+30000;
        console.warn('City stream fallback',cell.name,error);
      }finally{loading--;}
    }
    function update(camera,quality=2,now=performance.now()){
      if(!enable||hooks.testMode||now-last<180)return;
      last=now;
      const p=camera.position,maxCells=[5,8,12][quality]??8,reach=[165,220,300][quality]??220;
      const near=[...cells.values()].map(c=>({c,d:Math.hypot(c.x-p.x,c.z-p.z)}))
        .filter(({c,d})=>d<=reach+(c.state==='ready'?60:0))
        .sort((a,b)=>a.d-b.d||a.c.name.localeCompare(b.c.name)).slice(0,maxCells);
      // The visible world keeps its ordinary geometry at larger view distances.
      desired=new Set(near.map(({c})=>c.name));
      for(const c of cells.values())if(c.state==='ready'&&!desired.has(c.name))unload(c);
      for(const {c} of near)if(loading<2&&c.state==='idle'&&Date.now()>=c.retry)void load(c);
    }
    return {targets,active,fallback,cells,registerFallback,isActive,update,
      forceLoad:async name=>{const c=cells.get(name);if(!c)throw Error('Unknown city cell');desired.add(name);await load(c);return c.state==='ready';},
      forceUnload:name=>{const c=cells.get(name);if(c)unload(c);},
      get loading(){return loading;}};
  }
  root.FMCityStream={create,payload,decodePayload,dispose};
  if(typeof module!=='undefined')module.exports=root.FMCityStream;
})(typeof window!=='undefined'?window:globalThis);
