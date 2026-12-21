/* MAČKEJ F-M – render pilot 1. Pure governor, no world/physics dependencies. */
(function(root){
  'use strict';
  function create(mode=true){
    let scale=1,frames=0,ms=0,slow=0,fast=0,fps=null;
    const floor=.70,windowMs=2500;
    function reset(restore=false){frames=ms=slow=fast=0;fps=null;if(restore)scale=1;}
    return {
      get scale(){return scale;},get fps(){return fps;},get enabled(){return mode;},
      setEnabled(v){mode=!!v;reset(true);return scale;},
      reset,
      tick(elapsed,active=true){
        if(!active||!Number.isFinite(elapsed)||elapsed<=0||elapsed>1000){reset();return null;}
        frames++;ms+=elapsed;if(ms<windowMs)return null;
        fps=frames*1000/ms;frames=ms=0;
        const old=scale;
        if(mode){
          slow=fps<30?slow+1:0;fast=fps>45?fast+1:0;
          if(slow>=2){scale=Math.max(floor,Math.round((scale-.10)*100)/100);slow=fast=0;}
          if(fast>=3){scale=Math.min(1,Math.round((scale+.05)*100)/100);slow=fast=0;}
        }
        return {fps,scale,changed:old!==scale};
      }
    };
  }
  function baseRatio(quality,dpr){return [Math.min(dpr,.85),1,Math.min(dpr,1.15)][quality];}
  const api={create,baseRatio};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  else root.FMRenderPilot=api;
})(typeof window!=='undefined'?window:null);
