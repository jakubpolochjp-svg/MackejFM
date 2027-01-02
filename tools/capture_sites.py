"""Export fuel stations and Jana Čapka, or shopping fronts and the KB entrance with --stores."""
import argparse,pathlib,json,threading,functools,http.server
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--legacy-dir',type=pathlib.Path,required=True);parser.add_argument('--chromium',type=pathlib.Path,required=True);parser.add_argument('--bozana',action='store_true');parser.add_argument('--native',action='store_true');parser.add_argument('--civic',action='store_true');parser.add_argument('--stores',action='store_true');args=parser.parse_args();kind='bozana' if args.bozana else 'native' if args.native else 'civic' if args.civic else 'stores' if args.stores else 'sites';root=args.legacy_dir.resolve();html=(root/'Frydek-Mistek.html').read_text();marker='try {boot();} catch(error){fmLoadingFailure(error);}'
# Recover batches normally deferred to the HTML chunk renderer.
marker_batch='if(arrEligible(material))ARR.pool.push'
assert html.count(marker_batch)==1
html=html.replace(marker_batch, '''if(window.landmarkCapture){
 const geo=new THREE.BufferGeometry();
 geo.setAttribute("position",new THREE.Float32BufferAttribute(p,3));
 geo.setAttribute("uv",new THREE.Float32BufferAttribute(uv,2));
 geo.computeVertexNormals();scene.add(new THREE.Mesh(geo,material));
}else '''+marker_batch)
if args.stores:
 html=html.replace('  const polarka=signOnWall(landmarkSpecs[6]', '  window.storeBuild={signOnWall,frontage,box};if(window.captureBank)return;const polarka=signOnWall(landmarkSpecs[6]')
hook='''try {
  streetWorld();mkRoadIndex();const before=new Set(scene.children);window.landmarkCapture=true;
  const exportSite=(tag,fn)=>{
    const prior=new Set(scene.children);fn();
    for(const node of scene.children)if(!prior.has(node))node.userData.exportTag=tag;
  };
  if(!window.captureShops){
  for(const i of [2,9,14]){
    const [key,label,x,z,id]=MK_FUEL[i],rec=outerData().b.find(q=>q[5]===id);
    if(rec)mkFuelCanopy(outerRing(rec[0]),x,z,0,0,id);
    exportSite(key,()=>mkFuelStation(key,label,x,z,i));
  }
  for(const [id,fn] of [[SL121_ID,sl121Capka],[299919325,sl128Capka3084],[299919335,sl127Capka3082],[299919336,sl126Capka3081],[299919334,sl125Capka3083]]){
    const rec=outerData().b.find(q=>q[5]===id),ring=outerRing(rec[0]);
    if(ring.reduce((a,p,i)=>{const q=ring[(i+1)%ring.length];return a+p[0]*q[1]-p[1]*q[0]},0)<0)ring.reverse();
    exportSite(id,()=>{if(!fn(ring,rec[1]/10))throw Error('missing '+id)});
  }
  }else{
    for (const b of data.buildings)indexBuilding(b);
  for (const def of SHOPS.filter(q=>[91392426,200034929].includes(q.outer)||q.name==='Billa')){
    exportSite(def.name,()=>shStore(def));
  }
  exportSite('KB',()=>{
    window.captureBank=true;buildLandmarks();const {signOnWall,frontage,box}=window.storeBuild;const panel=signOnWall({id:"BU.29274793",face:[1598,1895]},'KOMERČNÍ BANKA','#ffffff','#26282c',9.4,1.32,4.2);
    if(!panel)throw Error('Missing KB');
    frontage(panel,7.8,3.2,'#33363a');
    box(9.4,.15,.23,panel.x+panel.nx*.26,panel.y+3.46,panel.z+panel.nz*.26,new THREE.MeshLambertMaterial({color:'#cf2538'}),panel.rotation);
  });
  }
  scene.updateMatrixWorld(true);
  window.MAG_EXPORT=[];
  for(const node of scene.children){if(before.has(node))continue;node.traverse(m=>{
    if(!m.isMesh||!m.geometry?.attributes?.position)return;
    const g=m.geometry,mat=m.material;if(Array.isArray(mat))return;
    const p=[],uv=[],n=[],ix=g.index?Array.from(g.index.array):Array.from({length:g.attributes.position.count},(_,i)=>i),pa=g.attributes.position,na=g.attributes.normal,ta=g.attributes.uv;
    for(let i=0;i<pa.count;i++){
      const v=new THREE.Vector3().fromBufferAttribute(pa,i).applyMatrix4(m.matrixWorld);p.push(v.x,v.y,v.z);
      if(na){const q=new THREE.Vector3().fromBufferAttribute(na,i).transformDirection(m.matrixWorld).normalize();n.push(q.x,q.y,q.z);}else n.push(0,1,0);
      if(ta)uv.push(ta.getX(i),ta.getY(i));else uv.push(0,0);
    }
    let map=null;try{if(mat.map?.image?.toDataURL)map=mat.map.image.toDataURL('image/png')}catch(e){}
    window.MAG_EXPORT.push({tag:node.userData.exportTag,vc:g.attributes.color?Array.from(g.attributes.color.array):null,p,n,uv,ix,color:mat.color?.toArray()||[1,1,1],transparent:!!mat.transparent,repeat:mat.map?.repeat?.toArray(),opacity:mat.opacity??1,map});
  });}
  window.MAG_DONE=true;console.info('MAG_CAPTURE_DONE',window.MAG_EXPORT.length);
}catch(e){window.MAG_ERROR=String(e.stack||e);window.MAG_DONE=true;console.error(e)}'''
if args.bozana:
 hook=hook[:hook.index('  if(!window.captureShops)')]+"""
  const kovarna=BOZ.find(b=>b.osm===91708451);
  BOZ.splice(0,BOZ.length,kovarna);
  t3OwnerScope=(key,fn)=>fn();
  t3Flush=()=>{
    for(const [color,boxes] of T3.box)for(const [x,y,z,ry,w,h,d] of boxes){
      const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshLambertMaterial({color}));
      o.position.set(x,y,z);o.rotation.y=ry;scene.add(o);
    }
    for(const [x,y,z,ux,uz,w,h] of T3.glass){
      const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,.025),new THREE.MeshLambertMaterial({color:0x324d55}));
      o.position.set(x,y,z);o.rotation.y=Math.atan2(-uz,ux);scene.add(o);
    }
  };
  exportSite('kovarna',()=>bozInit());
  """+hook[hook.index('scene.updateMatrixWorld(true);'):]
if args.native:
 html=html.replace("// Anenska: remove","const originalBuildings=data.buildings.slice(); // Anenska: remove",1)
 hook=hook[:hook.index('  if(!window.captureShops)')]+"""
  for(const [number,fn] of [[29274317,batchBuildingMesh],[29288396,batchBuildingMesh],
      [29288495,an689Make],[29288496,an690Build],[29276277,sl134Bozana],[29274314,pesiny100Native],
      [29276233,sl160Novodvorská],[29276234,sl160Novodvorská],[29276235,sl160Novodvorská],
      [29276241,sl101Native],[29274791,tes211Build],[29275578,tes214Build],[29287975,sok227Build],
      [30746599,sok228Annex],[29287979,cd205Build]]){
    const id='BU.'+number,b=originalBuildings.find(q=>q[0]===id);
    exportSite(id,()=>{if(fn(b)===false)throw Error('Missing '+id)});
  }
  """+hook[hook.index('scene.updateMatrixWorld(true);'):]
 hook=hook.replace('let map=null;try', 'let map=mat.map?.image?.src?.startsWith("data:image/")?mat.map.image.src:null;try').replace('tag:node.userData.exportTag','flip:mat.map?.flipY,tag:node.userData.exportTag')
if args.civic:
 hook=hook[:hook.index('  if(!window.captureShops)')]+"""
  for(const [id,fn] of [['BU.29287976',mkPolice88],['BU.29287978',mkCinema89]]){
    const b=data.buildings.find(q=>q[0]===id);
    exportSite(id,()=>fn(b));
  }
  """+hook[hook.index('scene.updateMatrixWorld(true);'):]
if args.stores:hook="window.captureShops=true;"+hook
assert html.count(marker)==1;patched=root/f'capture-{kind}.html';patched.write_text(html.replace(marker,hook,1))
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
with http.server.ThreadingHTTPServer(('127.0.0.1',0),handler) as server, sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=str(args.chromium.resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-gpu-sandbox'])
 page=browser.new_page(viewport={'width':960,'height':540});page.on('console',lambda msg:print('CONSOLE',msg.type,msg.text[:350],flush=True) if msg.type in ('error','warning') or 'MAG' in msg.text else None);page.on('pageerror',lambda err:print('PAGEERROR',str(err),flush=True));page.goto(f'http://127.0.0.1:{server.server_port}/'+patched.name,wait_until='load',timeout=150000);page.wait_for_function('window.MAG_DONE===true',timeout=180000);error=page.evaluate('window.MAG_ERROR||null');summary=page.evaluate('window.MAG_EXPORT.map(m=>({faces:m.ix.length/3,vertices:m.p.length/3,color:m.color,transparent:m.transparent,mapSize:m.map?.length||0}))');print('ERROR',error,'groups',len(summary),'faces',sum(m['faces'] for m in summary),flush=True);assert error is None and (len(summary)>50 if args.bozana else len(summary)>=15 if args.native else len(summary)==(2 if args.civic else 67 if args.stores else 256))
 (root/f'{kind}-capture-summary.json').write_text(json.dumps(summary,indent=2));(root/f'{kind}-capture.json').write_text(json.dumps(json.loads(page.evaluate('JSON.stringify(window.MAG_EXPORT)')),separators=(',',':')));browser.close()
