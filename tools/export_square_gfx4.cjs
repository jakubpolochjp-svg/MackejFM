// Offline extraction of game mesh functions, NOT a game/browser screenshot.
// Usage: node tools/export_square_preview.cjs /path/to/preview-directory
const fs=require('fs'),path=require('path'),vm=require('vm'),{createCanvas,loadImage,DOMMatrix}=require('@napi-rs/canvas');
const root=path.join(__dirname,'..'),out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const h=fs.readFileSync(path.join(root,'Frydek-Mistek.html'),'utf8'),slice=(a,b)=>{let x=h.indexOf(a),y=h.indexOf(b,x+1);if(x<0||y<0)throw Error(a+' '+b);return h.slice(x,y);};
const fun=name=>{let i=h.indexOf('\nfunction '+name+'(');if(i<0)throw Error(name);let e=h.indexOf('\n}',i);return h.slice(i,e+2);};
const src=fs.readFileSync(path.join(root,'fm-data/world.js'),'utf8');
const read=n=>JSON.parse(fs.readFileSync(path.join(root,'fm-data/square-block-'+String(n).padStart(2,'0')+'.js'),'utf8').split(/=(.*)/s)[1].replace(/;\s*$/,''));
const allModels=Array.from({length:11},(_,i)=>read(i+1)).flat();
const models=allModels.filter(m=>m.name.startsWith("Zámecké nám.")||Math.hypot(m.x-1130,m.z-1070)<110);
const ao=JSON.parse(fs.readFileSync(path.join(root,'fm-data/square-gfx-ao.js'),'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const lod=JSON.parse(fs.readFileSync(path.join(root,'fm-data/square-block-lod.js'),'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const glass=JSON.parse(fs.readFileSync(path.join(root,'fm-data/square-gfx-glass.js'),'utf8').replace(/^[^=]+=/,'').replace(/;\s*$/,''));
const world=JSON.parse(JSON.parse(src.split('JSON.parse(')[1].slice(0,src.split('JSON.parse(')[1].lastIndexOf(')'))));
const ctx={console,atob,document:{createElement:()=>createCanvas(1,1)},DOMMatrix,location:{hash:process.argv.includes("--gfx5")?"#squaregfx2=1&squaregfx5=1":"#squaregfx2=1"},renderer:{capabilities:{getMaxAnisotropy:()=>1,maxTextureSize:2048}},world,models,loadImage,Buffer,setTimeout,clearTimeout};
ctx.window=ctx;vm.createContext(ctx);
const code='{'+slice('const t="160"','\n{\nconst $ =')+'\nwindow.THREE=THREE;}';vm.runInContext(code,ctx);
const setup=`
const data=world,{width:W,depth:D,cols,rows,buildings,trees}=data;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const furniture=[],lampLens=new THREE.MeshLambertMaterial({color:"#e5debf"}),registerLamp=()=>{},v=(...x)=>new THREE.Vector3(...x),ZAM_FINE_N=4;
const scene=new THREE.Scene(),OUTER_CULL=[],terrainGrid=480,local=(x,z)=>[x+data.origin[0],z+data.origin[1]],start=local(358,146.3);
const ground=(x,z)=>sample(terrain,x,z);
const outerData=()=>null, localPublicTieGround=(x,z,h)=>h, zamFineCell=()=>false;
let STAR_TIE_STATE=null,BRUZ_TIE_STATE=null;
const arrEligible=()=>false, layers=[];
const outerChunkBatch=(p,uv,material)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.computeVertexNormals();scene.add(new THREE.Mesh(g,material));};
const landmarkById=new Map(),modernKinds=new Set(),CHURCH_KINDS=new Set(),landmarkWalls=new Map(),PEK_191={},NOVODVORSKA_160={},SL101={},ANT84={},BATCH_BUILDING_FOOTPRINTS={},ROW201=[],PUS_FACES18={},TGMF={},SH={groups:[]},RAD225_ID='none',PIV_MALT_ID='none';
const antoninFaceAt=()=>null,outerFreeAt=()=>false;
const insideBuilding=(x,z)=>buildings.some(b=>solid(x,z,b[2]));
const buckets=new Map(),indexBuilding=()=>{},sqEastAnyEdge=()=>false,ANTONIN_FACES={},sqEastEdge=()=>false,outerOpenAt=()=>false,polMergeStatic=()=>{},sq20CustomFront=()=>false;
`;
vm.runInContext(setup+'\n'+[
slice('function raster(encoded)','const PUS18='),
fun('sample'),fun('contains'),fun('solid'),fun('pointSegment'),fun('rng'),fun('texture'),
slice('const TREE_ROOT_INSET=','\nconst curated='),
fun('groundMesh'),fun('groundMeshRaw'),fun('localMaterial'),
fun('polPlaster'),fun('polGlass'),fun('polWindow'),fun('wallTexture'),fun('groundTexture'),
slice('function batch(material)','function wallTextureOld'),
slice('const archWalls=','function facadeRelief'),
slice('function facadeRelief','const buckets ='),
slice('const groundWalls=','function polFacade'),fun('polFacade'),fun('polRoofExtras'),
fun('wallBase'),slice('const SQF={','const PUS_FACES18='),fun('sqCollect'),fun('sqTex'),
fun('shMat'),fun('shBox'),fun('shFrontTex'),fun('shFront'),fun('sq20CoreAt'),fun('sq20CoreWall'),fun('shSquare').replace('seed++;','seed++; if(FM_SQUARE_RINGS.has(ring)||!targets.some(b=>b[2][0]===ring))continue;'),slice('const ZAM_RELIEF={','const RAD195='),
slice('let FM_SQUARE_BLOCK=new Map();','function roofBox'),fun('roofBox'),fun('squareDetails'),fun('zamSurfaceDetail'),slice('const ZAM_SURF={','// Courtyard-to-street links')
].join('\n'),ctx);
// Actual old roof/wall path and generic square facade overlay; unrelated city props excluded.
vm.runInContext(`
const allLayers=[...tileRoofs,castleCopper,roofMembrane,roofMetal,roofLead,roofBrick,...archWalls,...bareWalls,...plasterWalls.values(),...Object.values(wallAccents),...groundWalls,...polAcc.rail,polAcc.slab,...polAcc.door];
const rand=rng(479001);
const targets=buildings.filter(b=>models.some(m=>m.id===b[0]));
function previewFacades(){
 const center=[1135,1075],R=150,g=new THREE.Group(),done=new Set(),replaced=new Set(),rad195OK=false;
 scene.add(g);
 `+h.slice(h.indexOf('  for(const e of (sqCollect.list||[])){',h.indexOf('function sqFacadesInit()')),h.indexOf('  // The two actual back elevations')).replace('rad195OK&&e.id===RAD195.id','false')+`
}
function makeBefore(map){
 FM_SQUARE_BLOCK=map;FM_SQUARE_RINGS.clear();sqCollect.list=[];
 for(const b of targets)roofModel(b);
 for(const l of allLayers)l.render();
 previewFacades();
 shSquare([1135,1075],62,()=>buildings.filter(b=>b[2][0].some(p=>Math.hypot(p[0]-1135,p[1]-1075)<85)).map(b=>b[2][0]),{arcade:false});
}
function terrainPreview(){
 const g=new THREE.BufferGeometry(),p=[],uv=[],S=2;
 for(let x=900;x<1290;x+=S)for(let z=925;z<1240;z+=S){
  const q=[[x,z],[x+S,z],[x+S,z+S],[x,z+S]];
  for(const i of [0,2,1,0,3,2]){const [a,b]=q[i];p.push(a,groundMesh(a,b)-.02,b);uv.push(a/2.4,b/2.4);}
 }
 g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.computeVertexNormals();
 scene.add(new THREE.Mesh(g,localMaterial('#827f78','sett')));
}
window.makeBefore=makeBefore;window.terrainPreview=terrainPreview;window.scene=scene;window.groundMesh=groundMesh;window.targets=targets;`,ctx);
const rt=fs.readFileSync(path.join(root,'fm-data/square-block-runtime.js'),'utf8');vm.runInContext(rt,ctx);
let textureCounter=0,texMap=new Map();
async function exportScene(name){
 ctx.scene.updateMatrixWorld(true);const result=[];
 const expanded=[];
 ctx.scene.traverse(o=>{
  if(!o.isInstancedMesh||!o.userData.fmTree)return;
  const T=ctx.THREE, matrix=new T.Matrix4(), position=new T.Vector3(), color=new T.Color();
  for(let i=0;i<o.count;i++){
   o.getMatrixAt(i,matrix);position.setFromMatrixPosition(matrix);
   if(position.x<905||position.x>1285||position.z<930||position.z>1235||Math.hypot(position.x-1080,position.z-1090)>190)continue;
   const mat=o.material.clone();if(o.instanceColor){o.getColorAt(i,color);mat.color.multiply(color);}
   const m=new T.Mesh(o.geometry,mat);m.name='Tree '+o.userData.fmTree;m.matrixAutoUpdate=false;m.matrix.copy(matrix);expanded.push(m);
  }
  o.visible=false;
 });
 expanded.forEach(m=>ctx.scene.add(m));ctx.scene.updateMatrixWorld(true);
 ctx.scene.traverse(o=>{
  if(!o.isMesh||o.isInstancedMesh)return;const g=o.geometry,ps=g.attributes.position,uv=g.attributes.uv,col=g.attributes.color;
  const mats=Array.isArray(o.material)?o.material:[o.material],groups=Array.isArray(o.material)?g.groups:[{start:0,count:g.index?g.index.count:ps.count,materialIndex:0}],v=new ctx.THREE.Vector3();
  const verts=[];for(let i=0;i<ps.count;i++){v.fromBufferAttribute(ps,i).applyMatrix4(o.matrixWorld);verts.push(v.x,v.y,v.z);}
  const matInfo=mats.map(m=>{
   let tex=null;if(m.map){const img=m.map.image;if(!texMap.has(img)){const f='tex-'+(++textureCounter)+'.png';let c=img;if(!img.toBuffer){c=createCanvas(img.width,img.height);c.getContext('2d').drawImage(img,0,0);}fs.writeFileSync(path.join(out,f),c.toBuffer('image/png'));texMap.set(img,f);}tex=texMap.get(img);}
   return {color:m.color.toArray(),texture:tex,flipY:m.map?.flipY??true,vertexColors:m.vertexColors,smooth:!m.flatShading,opacity:m.opacity,transparent:m.transparent,alphaTest:m.alphaTest};
  });
  result.push({name:o.name,verts,uv:uv?Array.from(uv.array):null,color:col?Array.from(col.array):null,index:g.index?Array.from(g.index.array):null,groups,materials:matInfo});
 });
 const n=result.reduce((a,m)=>a+(m.index?.length??m.verts.length/3)/3,0);
 fs.writeFileSync(path.join(out,name+'.json'),JSON.stringify(result));console.log(name,n,'triangles',result.length,'meshes');
}
(async()=>{
 const rt=ctx.FMSquareBlock,T=ctx.THREE;
 for(const m of allModels){const g=rt.geometry(T,m),l=rt.lodGeometry(T,g,lod[m.id]);if(g.index.count!==m.triangles*3||!g.index.array.every(x=>x<m.vertices)||l.index.count!==lod[m.id].triangles*3)throw Error(m.id);g.dispose();l.dispose();}
 console.log('PASS geometry + LOD all',allModels.length);
 for(const [name,opts] of [['after',{gfx:true,gfx2:true,ao,glass,makeCanvas:()=>createCanvas(1,1)}]]){
  const prepared=await ctx.FMSquareBlock.prepare(ctx.THREE,models,ctx.groundMesh,true,loadImage,lod,opts);
  if(prepared.size!==models.length)throw Error('prepare failed');
  ctx.makeBefore(prepared);vm.runInContext('green();squareDetails();zamSurfaceDetail();',ctx);await exportScene(name);ctx.scene.clear();
 }
 ctx.terrainPreview();await exportScene('terrain');
})().catch(e=>{console.error(e);process.exit(1);});
