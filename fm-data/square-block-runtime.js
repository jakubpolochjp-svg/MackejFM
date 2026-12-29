/* MAČKEJ F-M, visual-only pilot. No collision, road or object-data mutation. */
(function(root){
  'use strict';
  function decodeBytes(encoded){
    if(typeof Uint8Array.fromBase64==='function')return Uint8Array.fromBase64(encoded);
    const raw=atob(encoded),bytes=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
    return bytes;
  }
  function decode(s,C){return new C(decodeBytes(s).buffer);}
  // Keep the original close-up map. A positive mip bias suppresses distant
  // window and roof shimmer in one texture lookup, without blurring the HUD.
  const filtered=new WeakSet();
  function filterFacade(material){
    if(!material.map||material.transparent||material.alphaTest||filtered.has(material))return;
    filtered.add(material);
    const prior=material.onBeforeCompile,key=material.customProgramCacheKey?.()||'';
    material.onBeforeCompile=function(shader,renderer){
      prior?.call(this,shader,renderer);
      shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
        #ifdef USE_MAP
          float fmMip=1.65*smoothstep(24.,135.,1./gl_FragCoord.w);
          diffuseColor*=texture2D(map,vMapUv,fmMip);
        #endif
      `);
    };
    material.customProgramCacheKey=()=>key+'-city-mip-1';
  }
  // Each GLB primitive has its own vertices. Preserve all texture coordinates,
  // wrapping, mipmaps and index order. A draw can select up to eight maps.
  function batchFacades(THREE,mesh){
    const materials=mesh.material,near=mesh.geometry,far=mesh.fmSquareLOD?.far;
    if(!far||near.groups.length<4||materials.some(m=>m.transparent||m.alphaTest||m.opacity!==1))return;
    const slots=new Uint16Array(near.attributes.position.count);
    const plans=[];
    for(const g of [near,far]){
      const groups=[];
      let end=0;
      for(const {start,count,materialIndex:i} of g.groups){
        if(start!==end||!materials[i]||count%3)return;
        end+=count;
        const batch=i===0?0:1+Math.floor((i-1)/8);
        const last=groups[groups.length-1];
        if(last&&last.batch===batch)last.count+=count;
        else groups.push({start,count,batch});
        for(let k=start;k<end;k++){
          const v=g.index.array[k];
          if(v>=slots.length||(slots[v]&&slots[v]!==i+1))return;
          slots[v]=i+1;
        }
      }
      if(end!==g.index.count)return;
      plans.push(groups);
    }
    const attr=new THREE.BufferAttribute(Uint8Array.from(slots,i=>i>1?(i-2)%8:0),1);
    // Keep source materials as texture owners for normal stream disposal.
    const first=materials.length;
    for(let i=1;i<first;i+=8){
      const maps=materials.slice(i,Math.min(first,i+8)).map(m=>m.map);
      const mat=new THREE.MeshLambertMaterial({map:maps[0],vertexColors:true,side:THREE.DoubleSide});
      mat.customProgramCacheKey=()=>'fm-facade-8-v1';
      mat.onBeforeCompile=shader=>{
        let declarations='',sample='vec4 texel=vec4(1.0);';
        for(let j=0;j<8;j++){
          const name=j?'fmMap'+j:'map';
          if(j){
            declarations+='uniform sampler2D '+name+';\n';
            shader.uniforms[name]={value:maps[j]||maps[0]};
          }
          sample+=(j?'else ':'')+'if(vFmSlot<'+(j+.5)+')texel=textureGrad('+name+',vMapUv,dx,dy);\n';
        }
        shader.vertexShader='attribute float fmSlot; varying float vFmSlot;\n'+shader.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\n vFmSlot=fmSlot;');
        // Calculate derivatives before non-uniform flow, including the same
        // distance bias as filterFacade on the single-map path.
        shader.fragmentShader='varying float vFmSlot;\n'+declarations+shader.fragmentShader.replace('#include <map_fragment>',
          'float fmBias=exp2(1.65*smoothstep(24.,135.,1./gl_FragCoord.w));\n'+
          'vec2 dx=dFdx(vMapUv)*fmBias,dy=dFdy(vMapUv)*fmBias;\n'+sample+'diffuseColor*=texel;');
      };
      materials.push(mat);
    }
    [near,far].forEach((g,n)=>{
      g.setAttribute('fmSlot',attr);
      g.clearGroups();
      for(const q of plans[n])g.addGroup(q.start,q.count,q.batch?first+q.batch-1:0);
    });
  }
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
  // One shared atlas. Each cell has overscan for the view-dependent window
  // reveal. Draw in local canvas coordinates, from back wall to foreground.
  function roomAtlas(makeCanvas){
    const c=makeCanvas();c.width=c.height=1024;
    const g=c.getContext('2d');
    const rect=(x,y,w,h,color)=>{g.fillStyle=color;g.fillRect(x,y,w,h);};
    const oval=(x,y,w,h,color,angle=0)=>{
      g.fillStyle=color;g.beginPath();g.ellipse(x,y,w,h,angle,0,Math.PI*2);g.fill();
    };
    const gradient=(x,y,r,a,b)=>{
      const light=g.createRadialGradient(x,y,0,x,y,r);
      light.addColorStop(0,a);light.addColorStop(1,b);return light;
    };
    const wood='#422e2b',iron='#252331',gold='#b18348';
    function lamp(x,y){
      rect(x-1,0,2,y,iron);
      rect(0,0,256,256,gradient(x,y,82,'#fff2bda6','#ffe8a500'));
      oval(x,y,19,12,wood);rect(x-19,y,38,5,gold);
      oval(x,y+5,18,3,'#ffffea');oval(x,y+7,5,4,'#fffce2');
    }
    function plant(x,y,s){
      g.save();g.translate(x,y);g.scale(s,s);
      for(let j=0;j<9;j++){
        const a=(j-4)*.31;
        oval(12*Math.sin(a),-14-12*Math.cos(a),4,15,j%2?'#314337':'#546244',a);
      }
      rect(-9,-14,18,14,'#975639');rect(-11,-15,22,4,'#c98758');g.restore();
    }
    function picture(x,y,w,h){
      rect(x,y,w,h,wood);rect(x+3,y+3,w-6,h-6,'#e9cda3');
      rect(x+7,y+7,w-14,h-14,'#718289');
      oval(x+w*.58,y+h*.38,5,5,'#ffcc7b');
      rect(x+7,y+h*.6,w-14,h*.4-7,'#435555');
    }
    for(let i=0;i<16;i++){
      g.save();g.translate((i%4)*256,(i>>2)*256);
      g.beginPath();g.rect(0,0,256,256);g.clip();
      const side=i%2,focus=side?165:92;
      rect(0,0,256,256,gradient(focus,98,190,'#fff0c8','#76534b'));
      rect(0,164,256,92,'#563731');rect(0,161,256,5,gold);
      for(let j=0;j<8;j++)rect(16+j*32,171,27,42,'#714834');
      rect(0,214,256,42,'#332832');
      if(i<4){ // dining rooms
        if(i<2)picture(side?55:141,79,57,45);
        else{
          const x=side?77:180;
          oval(x,104,39,39,wood);rect(x-39,104,78,78,wood);
          oval(x,104,34,34,'#825844');rect(x-34,104,68,78,'#825844');
          for(let j=0;j<3;j++)rect(x-34,102+j*24,68,4,wood);
          plant(x,148,1.3);
        }
        lamp(focus,56+i*5);
        for(const x of [57,189]){
          rect(x-20,145,40,9,wood);
          for(let k=-18;k<=18;k+=9)rect(x+k,150,3,69,wood);
        }
        rect(118,178,11,45,iron);oval(123,218,36,4,iron);
        oval(123,180,69,7,wood);oval(123,176,69,5,'#bd855b');
        plant(side?145:90,174,.77);
        rect(side?88:148,165,14,9,'#ffedcb');oval(side?95:155,174,13,2,'#efcca5');
      }else if(i<8){ // illuminated shelves
        for(let x=28;x<236;x+=65){
          if((i===6&&x===93)||(i===7&&x===158)){
            picture(x+6,76,51,60);plant(x+31,180,1.45);continue;
          }
          rect(x,48,62,132,wood);
          for(let r=0;r<4;r++){
            const y=52+31*r;
            rect(x+3,y,56,28,gradient(x+31,y,40,'#ffebae','#a26a43'));
            rect(x+4,y,54,2,'#ffffd3');
            for(let j=0;j<4;j++){
              const h=7+(r*7+j*3+i+x)%13;
              rect(x+7+j*12,y+28-h,9,h,[iron,'#8e4839','#e6b981','#466362'][(j+r+i)%4]);
              rect(x+8+j*12,y+31-h,7,2,'#ecc181');
            }
          }
        }
        rect(35,183,187,52,wood);rect(30,180,197,6,gold);plant(focus,180,.83);
      }else if(i<12){ // display counters
        lamp(focus,57);picture(side?52:154,82,49,60);
        for(let j=0;j<3;j++){
          const x=45+j*59,y=158-((j+i)%3)*16;
          rect(x,y,53,220-y,['#795348','#4a5550','#ac8051'][j]);
          rect(x-2,y,57,4,'#ffdda0');
          if(j===1||i%2)plant(x+26,y,.8+j*.14);
          else{oval(x+27,y-13,12,14,'#466164');rect(x+21,y-35,12,18,'#466164');}
        }
      }else{ // upper rooms
        if(i<14)picture(94,90,64,48);
        else for(let j=0;j<7;j++)rect(0,40+j*10,256,5,'#916957');
        for(const x of [16,179])for(let j=0;j<10;j++)
          rect(x+6*j,0,7,244,j%2?'#804c3d':'#aa7253');
        rect(focus-2,124,4,63,wood);rect(focus-19,120,38,25,'#ffe4a0');
        rect(0,0,256,256,gradient(focus,142,54,'#fff3c194','#fff2c000'));
        rect(32,185,192,43,wood);plant(side?95:153,185,.88);
      }
      g.restore();
    }
    return c;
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
    // Keep the decorative style consistent across adjacent panes of a shop.
    const house=Number(m.name.match(/nám\. (\d+)/)?.[1]);
    const type=[22,25,43,1259,1264].includes(house)?0:
      [42,44,48,1249,1250,1255].includes(house)?1:2;
    g.setAttribute('fmStyle',new THREE.BufferAttribute(new Uint8Array(count).fill(type),1));
    g.setAttribute('fmPane',new THREE.BufferAttribute(packed,4,true));
    return true;
  }
  function nightMaterial(material,night,rooms){
    const lit=material.clone();
    lit.onBeforeCompile=shader=>{
      shader.uniforms.fmDusk=night;
      shader.uniforms.fmRooms={value:rooms};
      const varying='varying vec4 vPane; varying vec4 vRoomRay; varying float vFloor;\n';
      shader.vertexShader='attribute vec4 fmPane; attribute float fmStyle; '+varying+shader.vertexShader.replace(
        '#include <begin_vertex>',`#include <begin_vertex>
        vPane=fmPane;
        vFloor=position.y;
        vec3 ray=(modelMatrix*vec4(position,1.)).xyz-cameraPosition;
        // Match the dominant horizontal axis used by build_square_glass_full.
        vRoomRay=vec4(abs(normal.z)>abs(normal.x)?ray.x:ray.z,ray.y,length(ray),fmStyle);`);
      shader.fragmentShader='uniform float fmDusk; uniform sampler2D fmRooms; '+varying+shader.fragmentShader.replace(
        '#include <opaque_fragment>',`
        outgoingLight+=fmDusk*diffuseColor.rgb*(vec3(.024,.031,.048)+vec3(.54,.31,.135)*vPane.w);
        if(vPane.z>0.001){
          vec2 pane=vPane.xy;
          float seed=floor(vPane.z*255.+.5)/255.;
          float shop=1.-smoothstep(3.6,4.4,vFloor);
          float occupied=step(.63-.44*shop,seed);
          vec3 tint=mix(vec3(1.,.53,.22),vec3(1.,.87,.67),fract(17.*seed));
          vec2 edge=smoothstep(vec2(0.),vec2(.085),min(pane,1.-pane));
          float interior=(.36+.64*edge.x*edge.y)*(.46+.54*pane.y);
          vec3 room=vec3(.68);
          if(vRoomRay.z<60.){
            vec2 sight=vRoomRay.xy/max(.25,vRoomRay.z);
            vec2 uv=.16+.68*pane+vec2(.135,.10)*sight;
            float row=vFloor<4.?vRoomRay.w:3.;
            vec2 tile=vec2(mod(floor(seed*255.+.5),4.),row);
            vec3 decor=texture2D(fmRooms,(tile+vec2(uv.x,1.-uv.y))*.25).rgb;
            float closeUp=1.-smoothstep(32.,60.,vRoomRay.z);
            room=mix(room,.045+decor*1.35,closeUp);
            // Blue sky reflection grows at grazing angles. In daylight the
            // interior is subdued behind the existing baked glass gradient.
            float glare=clamp(dot(sight,sight),0.,1.);
            float sky=smoothstep(-.19,.18,sight.y+.11*(pane.y-.5));
            vec3 reflected=mix(vec3(.021,.035,.041),vec3(.088,.154,.235),sky);
            outgoingLight+=reflected*(.26+.60*glare)*edge.x*edge.y*closeUp*(1.-fmDusk);
            outgoingLight=mix(outgoingLight,outgoingLight*.63+decor*.105,
              closeUp*(1.-fmDusk)*(1.-glare*.75));
            outgoingLight+=closeUp*glare*vec3(.032,.054,.085)*(.25+.75*pane.y);
          }
          outgoingLight+=fmDusk*(tint*room*interior*occupied*(.23+.40*fract(seed*29.)+.16*shop)
            +vec3(.017,.036,.068)*(.25+.75*pane.y));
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
    let rooms=null;
    if(options.night&&options.gfx2&&options.makeCanvas)try{
      rooms=new THREE.Texture(roomAtlas(options.makeCanvas));
      rooms.flipY=false;rooms.colorSpace=THREE.SRGBColorSpace;rooms.needsUpdate=true;
    }catch(e){console.warn('Square window fallback',e);}
    const lit=new Map();
    await Promise.all(models.map(async m=>{
      let g,materials=[];
      try{
        const base=ground(m.x,m.z,m),y=options.fitDatum?options.fitDatum(m.id,base):base;
        if(!Number.isFinite(y))throw Error('Square block ground');
        if(m.indexType==='u32'&&options.uint32===false)throw Error('32-bit indices unsupported');
        g=geometry(THREE,m);
        options.fitFoundation?.(m,g,y);
        const pilot=options.gfx&&options.ao&&options.ao[m.id];
        const plasterOK=pilot&&plaster&&plasterUV(g);
        if(pilot)applyAO(g,pilot);
        const glassOK=pilot&&options.gfx2&&options.glass&&applyGlass(g,options.glass[m.id]);
        const images=await Promise.all(m.images.map((url,i)=>tex(url,options.gfx2&&m.id==="BU.29274925"?i:-1)));
        materials=[plasterOK?plaster:solid,...images.map(map=>new THREE.MeshLambertMaterial({map,vertexColors:true,side:THREE.DoubleSide}))];
        if(glassOK&&rooms&&nightFront(THREE,g,m,y,options.glass[m.id],options.lamps||[])){
          const base=materials[0];
          if(!lit.has(base))lit.set(base,nightMaterial(base,options.night,rooms));
          materials[0]=lit.get(base);
        }
        for(const e of m.extraMaterials||[]){
          const map=e.image>=0?images[e.image]:null;
          materials.push(new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide,map,opacity:e.opacity,transparent:e.alphaMode==='BLEND',alphaTest:e.alphaMode==='MASK'?e.cutoff:0,depthWrite:e.alphaMode!=='BLEND'}));
        }
        for(const mat of materials)filterFacade(mat);
        const mesh=new THREE.Mesh(g,materials);mesh.name='Square block: '+m.name;
        mesh.position.set(m.x,y,m.z);mesh.castShadow=!!(glassOK&&options.shadow);mesh.receiveShadow=!!(glassOK&&options.shadow);
        mesh.matrixAutoUpdate=false;mesh.updateMatrix();
        // Distant geometry is optional; full original GLB representation remains the fallback.
        if(lod[m.id])try {
          const low=lodGeometry(THREE,g,lod[m.id]);
          mesh.fmSquareLOD={near:g,far:low,active:false};
        }catch(e){console.warn('Square LOD fallback',m.id,e);}
        // Slot 0 remains separate, including the square's plaster and night shader.
        if(options.batchMaps&&!m.extraMaterials?.length)batchFacades(THREE,mesh);
        result.set(m.id,mesh);
      }catch(e){if(g)g.dispose();for(const mat of materials.slice(1))mat.dispose();console.warn('Square block fallback',m.id,e);}
    }));
    if(!result.size)solid.dispose();
    return result;
  }
  function selectLOD(mesh,distanceSquared,quality=2){
    const l=mesh.fmSquareLOD;if(!l)return false;
    const limit=l.active?[42,60,95][quality]:[55,78,120][quality];
    const far=distanceSquared>limit*limit;
    if(far!==l.active){mesh.geometry=far?l.far:l.near;l.active=far;}
    return far;
  }
  function loadImage(url){return new Promise((resolve,reject)=>{
    const image=new Image(),timer=setTimeout(()=>reject(Error('Image timeout')),8000);
    image.onload=()=>{clearTimeout(timer);resolve(image);};
    image.onerror=()=>{clearTimeout(timer);reject(Error('Image decode failed'));};image.src=url;
  });}
  // Source blocks are separate files. Exact historical #squareblock=N still
  // hides later blocks; missing model data leaves the original city fallback.
  function selectModels(data,hash='',active=new Map()){
    const raw=/(?:[#&])squareblock=(\d+)(?:&|$)/.exec(hash);
    const limit=raw?Number(raw[1]):Infinity;
    const blocks=Object.keys(data).filter(k=>/^squareBlock\d+$/.test(k))
      .sort((a,b)=>Number(a.slice(11))-Number(b.slice(11)));
    return blocks.filter(k=>Number(k.slice(11))<=limit)
      .flatMap(k=>Array.isArray(data[k])?data[k]:[]).filter(m=>!active.has(m.id));
  }
  function selectLodData(data){
    const out={...data.squareBlockLod};
    for(const k of Object.keys(data).filter(k=>/^squareBlockLod\d+$/.test(k)).sort()){
      for(const [id,value] of Object.entries(data[k]||{})){
        if(Object.prototype.hasOwnProperty.call(out,id))throw Error('Duplicate LOD '+id);
        out[id]=value;
      }
    }
    return out;
  }
  root.FMSquareBlock={batchFacades,decodeBytes,filterFacade,decode,geometry,lodGeometry,prepare,loadImage,selectLOD,nightFront,applyAO,plasterTile,plasterUV,applyGlass,lightProfile,roofWeather,selectModels,selectLodData};
  if(typeof module!=='undefined')module.exports=root.FMSquareBlock;
})(typeof window!=='undefined'?window:globalThis);
