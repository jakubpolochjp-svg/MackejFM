window.dumpCity=()=>{
 const y=new Int16Array(1025*1009);
 let i=0;
 for(let z=30;z<=2046;z+=2)for(let x=40;x<=2088;x+=2)y[i++]=Math.round(groundMesh(x,z)*100);
 const c=document.createElement('canvas');c.width=6144;c.height=6048;
 const ctx=c.getContext('2d');ctx.scale(3,3);ctx.translate(-40,-30);
 let tiles=0;
 scene.traverse(o=>{if(o.userData.fmLand){o.geometry.computeBoundingBox();const box=o.geometry.boundingBox;ctx.drawImage(o.material.map.image,box.min.x,box.min.z,box.max.x-box.min.x,box.max.z-box.min.z);tiles++}});
 const bytes=new Uint8Array(y.buffer);let binary='';
 for(let i=0;i<bytes.length;i+=16384)binary+=String.fromCharCode(...bytes.subarray(i,i+16384));
 return [tiles,btoa(binary),c.toDataURL('image/jpeg',.93).split(',')[1]];
};
