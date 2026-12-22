/* MAČKEJ F-M, visual-only pilot. No collision, road or object-data mutation. */
(function(root){
  'use strict';
  function decode(s,C){return new C(Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer);}
  function geometry(THREE,m){
    const g=new THREE.BufferGeometry();
    for(const [name,field,size] of [['position','p',3],['normal','n',3],['color','c',3],['uv','uv',2]])
      g.setAttribute(name,new THREE.BufferAttribute(decode(m[field],Float32Array),size));
    g.setIndex(new THREE.BufferAttribute(decode(m.i,m.indexType==='u32'?Uint32Array:Uint16Array),1));
    if(g.attributes.position.count!==m.vertices||g.index.count!==m.triangles*3)throw Error('Square block count');
    for(const [start,count,slot] of m.groups)g.addGroup(start,count,slot);
    g.computeBoundingSphere();return g;
  }
  function lodGeometry(THREE,near,m){
    const g=new THREE.BufferGeometry(),indices=decode(m.i,m.indexType==='u32'?Uint32Array:Uint16Array);
    if(indices.length!==m.triangles*3||m.vertices!==near.attributes.position.count||!indices.every(i=>i<m.vertices))throw Error('Square LOD index');
    for(const [name,attr] of Object.entries(near.attributes))g.setAttribute(name,attr);
    g.setIndex(new THREE.BufferAttribute(indices,1));
    let offset=0;
    for(const [start,count,slot] of m.groups){
      if(start!==offset||count%3!==0||!near.groups.some(q=>q.materialIndex===slot))throw Error('Square LOD group');
      g.addGroup(start,count,slot);offset+=count;
    }
    if(offset!==indices.length)throw Error('Square LOD group count');
    g.boundingSphere=near.boundingSphere.clone();return g;
  }
  // Optional pilot: bake measured local occlusion into existing RGB attributes.
  // No extra per-frame shader, lights, geometry, draw calls or shadow maps for AO.
  function applyAO(g,entry){
    if(!entry||entry.vertices!==g.attributes.color.count)return false;
    const a=decode(entry.factor,Uint8Array),c=g.attributes.color.array;
    if(a.length*3!==c.length||a.some(v=>v<122))return false;
    for(let i=0;i<a.length;i++){const f=a[i]/255;c[3*i]*=f;c[3*i+1]*=f;c[3*i+2]*=f;}
    return true;
  }
  // Procedural original tile, periodic noise; white patch for surfaces not classified as plaster.
  function plasterTile(makeCanvas){
    const c=makeCanvas();c.width=c.height=256;
    const ctx=c.getContext('2d'),img=ctx.createImageData(256,256);
    const lattice=(x,y,n)=>{
      x=(x%n+n)%n;y=(y%n+n)%n;
      let h=Math.imul(x+3819,374761393)^Math.imul(y+57,668265263)^Math.imul(n,1274126177);
      h=Math.imul(h^(h>>>13),1274126177);return ((h^(h>>>16))>>>0)/4294967296;
    };
    const noise=(x,y,n)=>{
      const u=x*n/256,v=y*n/256,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j;
      const s=a*a*(3-2*a),t=b*b*(3-2*b);
      return (1-t)*((1-s)*lattice(i,j,n)+s*lattice(i+1,j,n))+t*((1-s)*lattice(i,j+1,n)+s*lattice(i+1,j+1,n));
    };
    for(let y=0;y<256;y++)for(let x=0;x<256;x++){
      const v=245+(noise(x,y,5)-.5)*12+(noise(x,y,17)-.5)*14+(noise(x,y,53)-.5)*13+(noise(x,y,127)-.5)*9;
      const val=(x<5&&y<5)?255:Math.round(Math.max(222,Math.min(255,v)));
      const i=(y*256+x)*4;img.data[i]=img.data[i+1]=img.data[i+2]=val;img.data[i+3]=255;
    }
    ctx.putImageData(img,0,0);return c;
  }
  function plasterUV(g){
    const pos=g.attributes.position.array,n=g.attributes.normal.array,c=g.attributes.color.array,uv=g.attributes.uv.array,ix=g.index.array;
    const solid=new Set(),other=new Set();
    for(const a of g.groups)for(let k=a.start;k<a.start+a.count;k++)(a.materialIndex===0?solid:other).add(ix[k]);
    if([...solid].some(i=>other.has(i)))return false; // never disturb source image UVs
    for(const i of solid){
      const o=i*3,lo=Math.min(c[o],c[o+1],c[o+2]),hi=Math.max(c[o],c[o+1],c[o+2]);
      // Light neutral, mostly vertical surfaces only; not a claim of exact real-world material.
      if(lo>.20&&hi-lo<.25&&Math.abs(n[o+1])<.55){
        uv[2*i]=(Math.abs(n[o])>Math.abs(n[o+2])?pos[o+2]:pos[o])/.8;
        uv[2*i+1]=pos[o+1]/.8;
      }else uv[2*i]=uv[2*i+1]=2.5/256;
    }
    return true;
  }
  // Only original GLB glass-tagged vertices. Static gradient simulates sky bounce,
  // not camera-dependent reflection or transparent interiors. No shader/geometry/draw additions.
  function applyGlass(g,entry){
    if(!entry||entry.vertices!==g.attributes.color.count)return false;
    const ids=decode(entry.indices,entry.indexType==='u32'?Uint32Array:Uint16Array),h=decode(entry.height,Uint8Array),c=g.attributes.color.array;
    if(ids.length!==h.length||ids.some(i=>i>=entry.vertices))return false;
    for(let k=0;k<ids.length;k++){
      const i=ids[k]*3,y=h[k]/255,t=.12+.72*y*y;
      const sky=[.27,.39,.51];
      for(let j=0;j<3;j++)c[i+j]=Math.min(1,c[i+j]*(1-t)*.82+sky[j]*t);
    }
    return true;
  }
  // Packed once, shared by both LODs. RGB = pane UV and room key (zero
  // reserved for masonry). Alpha = bounce from the square's fixed lanterns.
  function nightFront(THREE,g,m,y,entry,lamps){
    const count=g.attributes.position.count;
    if(!entry?.room||entry.vertices!==count)return false;
    const ids=decode(entry.indices,entry.indexType==='u32'?Uint32Array:Uint16Array);
    const room=decode(entry.room,Uint8Array),height=decode(entry.height,Uint8Array);
    if(room.length!==2*ids.length||height.length!==ids.length||ids.some(i=>i>=count))return false;
    const packed=new Uint8Array(count*4),p=g.attributes.position.array;
    for(let k=0;k<ids.length;k++){
      const i=ids[k]*4;
      packed[i]=room[k*2];packed[i+1]=height[k];packed[i+2]=Math.max(1,room[k*2+1]);
    }
    for(let i=0;i<count;i++){
      const x=m.x+p[3*i],z=m.z+p[3*i+2],h=y+p[3*i+1];
      let energy=0;
      for(const light of lamps){
        const d2=(x-light.x)**2+(z-light.z)**2+1.6*(h-light.y)**2;
        if(d2<400)energy+=(1-d2/400)**2/(1+d2/55);
      }
      packed[i*4+3]=Math.round(255*Math.min(1,energy));
    }
    g.setAttribute('fmPane',new THREE.BufferAttribute(packed,4,true));
    return true;
  }
  function nightMaterial(material,night){
    const lit=material.clone();
    lit.onBeforeCompile=shader=>{
      shader.uniforms.fmDusk=night;
      shader.vertexShader='attribute vec4 fmPane; varying vec4 vPane; varying float vFloor;\n'+shader.vertexShader.replace(
        '#include <begin_vertex>','#include <begin_vertex>\nvPane=fmPane; vFloor=position.y;');
      shader.fragmentShader='uniform float fmDusk; varying vec4 vPane; varying float vFloor;\n'+shader.fragmentShader.replace(
        '#include <opaque_fragment>',`
        if(fmDusk>0.001){
          outgoingLight+=fmDusk*diffuseColor.rgb*(vec3(.024,.031,.048)+vec3(.54,.31,.135)*vPane.w);
          if(vPane.z>0.001){
            vec2 pane=vPane.xy;
            float seed=vPane.z;
            float shop=1.0-smoothstep(3.6,4.4,vFloor);
            float occupied=step(.63-.44*shop,seed);
            float warmth=fract(17.0*seed);
            vec3 tint=mix(vec3(1.,.45,.16),vec3(1.,.79,.52),warmth);
            vec2 edge=smoothstep(vec2(0.),vec2(.085),min(pane,1.-pane));
            float curtain=.76+.24*smoothstep(.04,.26,min(pane.x,1.-pane.x));
            float interior=(.36+.64*edge.x*edge.y)*curtain*(.46+.54*pane.y);
            outgoingLight+=fmDusk*(tint*interior*occupied*(.23+.40*fract(seed*29.)+.16*shop)
              +vec3(.017,.036,.068)*(.25+.75*pane.y));
          }
        }
        #include <opaque_fragment>`);
    };
    return lit;
  }
  // Fade local existing-light adjustment in and out, preserving day/night cycle.
  function lightProfile(x,z,night,nightBounce=false){
    const d=Math.hypot(x-1153,z-1100),r=Math.max(0,Math.min(1,(130-d)/55));
    const weight=r*r*(3-2*r), n=Math.max(0,Math.min(1,night));
    const k=weight*(1-n);
    // Retain sky fill on shaded stone after sunset without adding lights.
    const bounce=nightBounce ? weight*n*n : 0;
    return {strength:k,sun:1+.16*k,hemi:1-.20*k+.32*bounce,fill:1-.12*k+.18*bounce,g:1-.055*k,b:1-.17*k};
  }
  // Original roof image remains the base; periodic, low-amplitude baked weathering.
  // Same dimensions, UVs, draw calls, sampler and original triangle groups.
  function roofWeather(image,makeCanvas,kind){
    const c=makeCanvas();c.width=image.width;c.height=image.height;
    const ctx=c.getContext('2d');ctx.drawImage(image,0,0);
    const im=ctx.getImageData(0,0,c.width,c.height),d=im.data;
    const w=c.width,h=c.height,hash=(x,y)=>{let n=Math.imul(x+41,374761393)^Math.imul(y+71,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967296;};
    for(let y=0;y<h;y++)for(let x=0;x<w;x++){
      const u=x/w*Math.PI*2,v=y/h*Math.PI*2;
      const large=Math.sin(3*u+Math.sin(2*v))*Math.cos(2*v-u);
      const fine=hash(x,y)-.5;
      const gain=kind===0?1.09+large*.12+fine*.075:1.04+large*.055+fine*.035;
      const i=(y*w+x)*4;for(let k=0;k<3;k++)d[i+k]=Math.min(255,Math.round(d[i+k]*gain));
    }
    ctx.putImageData(im,0,0);return c;
  }
  async function prepare(THREE,models,ground,enabled,loadImage,lod={},options={}){
    const result=new Map();if(!enabled)return result;
    const cache=new Map();
    const tex=async(url,roof=-1)=>{
      const key=roof<0?url:roof+'|'+url;
      if(!cache.has(key))cache.set(key,(async()=>{
        let img=await loadImage(url);
        if(roof>=0&&options.makeCanvas)try{img=roofWeather(img,options.makeCanvas,roof);}catch(e){console.warn('Castle roof texture fallback',e);}
        const t=new THREE.Texture(img);
        t.anisotropy=Math.max(1,Math.min(4,Number(options.anisotropy)||1));t.flipY=false;t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.needsUpdate=true;return t;
      })());
      return cache.get(key);
    };
    const solid=new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide});
    let plaster=null;
    if(options.gfx&&options.makeCanvas)try{
      const map=new THREE.Texture(plasterTile(options.makeCanvas));map.flipY=false;map.colorSpace=THREE.SRGBColorSpace;map.wrapS=map.wrapT=THREE.RepeatWrapping;map.anisotropy=Math.max(1,Math.min(4,Number(options.anisotropy)||1));map.needsUpdate=true;
      plaster=new THREE.MeshLambertMaterial({vertexColors:true,map,side:THREE.DoubleSide});
    }catch(e){console.warn('Square plaster fallback',e);}
    const lit=new Map();
    await Promise.all(models.map(async m=>{
      let g,materials=[];
      try{
        const y=ground(m.x,m.z,m);if(!Number.isFinite(y))throw Error('Square block ground');
        if(m.indexType==='u32'&&options.uint32===false)throw Error('32-bit indices unsupported');
        g=geometry(THREE,m);
        const pilot=options.gfx&&options.ao&&options.ao[m.id];
        const plasterOK=pilot&&plaster&&plasterUV(g);
        if(pilot)applyAO(g,pilot);
        const glassOK=pilot&&options.gfx2&&options.glass&&applyGlass(g,options.glass[m.id]);
        const images=await Promise.all(m.images.map((url,i)=>tex(url,options.gfx2&&m.id==="BU.29274925"?i:-1)));
        materials=[plasterOK?plaster:solid,...images.map(map=>new THREE.MeshLambertMaterial({map,vertexColors:true,side:THREE.DoubleSide}))];
        if(glassOK&&options.night&&nightFront(THREE,g,m,y,options.glass[m.id],options.lamps||[])){
          const base=materials[0];
          if(!lit.has(base))lit.set(base,nightMaterial(base,options.night));
          materials[0]=lit.get(base);
        }
        for(const e of m.extraMaterials||[]){
          const map=e.image>=0?images[e.image]:null;
          materials.push(new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide,map,opacity:e.opacity,transparent:e.alphaMode==='BLEND',alphaTest:e.alphaMode==='MASK'?e.cutoff:0,depthWrite:e.alphaMode!=='BLEND'}));
        }
        const mesh=new THREE.Mesh(g,materials);mesh.name='Square block: '+m.name;
        mesh.position.set(m.x,y,m.z);mesh.castShadow=!!(glassOK&&options.shadow);mesh.receiveShadow=!!(glassOK&&options.shadow);
        mesh.matrixAutoUpdate=false;mesh.updateMatrix();
        // Distant geometry is optional; full original GLB representation remains the fallback.
        if(lod[m.id])try {
          const low=lodGeometry(THREE,g,lod[m.id]);
          mesh.fmSquareLOD={near:g,far:low,active:false};
        }catch(e){console.warn('Square LOD fallback',m.id,e);}
        result.set(m.id,mesh);
      }catch(e){if(g)g.dispose();for(const mat of materials.slice(1))mat.dispose();console.warn('Square block fallback',m.id,e);}
    }));
    if(!result.size)solid.dispose();
    return result;
  }
  function selectLOD(mesh,distanceSquared,quality=2){
    const l=mesh.fmSquareLOD;if(!l)return false;
    const limit=l.active?[58,80,135][quality]:[75,100,160][quality];
    const far=distanceSquared>limit*limit;
    if(far!==l.active){mesh.geometry=far?l.far:l.near;l.active=far;}
    return far;
  }
  function loadImage(url){return new Promise((resolve,reject)=>{
    const image=new Image(),timer=setTimeout(()=>reject(Error('Image timeout')),8000);
    image.onload=()=>{clearTimeout(timer);resolve(image);};
    image.onerror=()=>{clearTimeout(timer);reject(Error('Image decode failed'));};image.src=url;
  });}
  root.FMSquareBlock={decode,geometry,lodGeometry,prepare,loadImage,selectLOD,nightFront,applyAO,plasterTile,plasterUV,applyGlass,lightProfile,roofWeather};
  if(typeof module!=='undefined')module.exports=root.FMSquareBlock;
})(typeof window!=='undefined'?window:globalThis);
