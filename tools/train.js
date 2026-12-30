window.dumpCity=()=>{
 trnMaterials();TRN.tpl={};
 const tex={},models={};
 function mesh(geo,mat,key,offset=[0,0,0],scale=[1,1,1],flip=false){
   if(Array.isArray(mat))mat=mat[0];if(!mat)mat=new THREE.MeshLambertMaterial({color:'#aaaaaa'});
   const attrs=geo.attributes, a=k=>attrs[k]?Array.from(attrs[k].array):[];
   if(mat.map&&!tex[key]){
     const img=mat.map.image;
     const c=document.createElement("canvas");c.width=img.width;c.height=img.height;
     c.getContext("2d").drawImage(img,0,0);
     tex[key]=c.toDataURL().split(",")[1];
   }
   return {p:a('position'),n:a('normal'),uv:a('uv'),c:a('color'),ix:geo.index?Array.from(geo.index.array):[],offset,scale,flip,key,color:mat.color?.toArray()||[1,1,1],flipY:mat.map?.flipY};
 }
 for(const kind of [814,914]){
   const t=trnTemplate(kind),arr=[];
   for(const [k,g] of t.ext)arr.push(mesh(g,TRN.mats[k],k));
   for(const [k,g] of t.ws)for(const z of [-TRN.AX,TRN.AX])arr.push(mesh(g,TRN.mats[k],k,[0,.42,z]));
   for(const d of t.doors)arr.push(mesh(new THREE.BoxGeometry(1,1,1),TRN.mats.doorR,'doorR',[1.505*d.s,d.y,d.z0],[.05,d.h,d.w-.02],d.s<0));
   models[kind]=arr;
 }
 return JSON.stringify({tex,models});
};
