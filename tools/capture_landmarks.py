"""Capture the old HTML buildLandmarks exterior overlay exactly as drawn."""
import argparse,pathlib,json,threading,functools,http.server
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--legacy-dir',type=pathlib.Path,required=True);parser.add_argument('--chromium',type=pathlib.Path,required=True);args=parser.parse_args();root=args.legacy_dir.resolve();html=(root/'Frydek-Mistek.html').read_text();marker='try {boot();} catch(error){fmLoadingFailure(error);}'
# Recover batches normally deferred to the HTML chunk renderer.
marker_batch='if(arrEligible(material))ARR.pool.push'
assert html.count(marker_batch)==1
html=html.replace(marker_batch, '''if(window.landmarkCapture){
 const geo=new THREE.BufferGeometry();
 geo.setAttribute("position",new THREE.Float32BufferAttribute(p,3));
 geo.setAttribute("uv",new THREE.Float32BufferAttribute(uv,2));
 geo.computeVertexNormals();scene.add(new THREE.Mesh(geo,material));
}else '''+marker_batch)
hook='''try {
  streetWorld();mkRoadIndex();const before=new Set(scene.children);window.landmarkCapture=true;buildLandmarks();scene.updateMatrixWorld(true);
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
    window.MAG_EXPORT.push({p,n,uv,ix,color:mat.color?.toArray()||[1,1,1],transparent:!!mat.transparent,repeat:mat.map?.repeat?.toArray(),opacity:mat.opacity??1,map});
  });}
  window.MAG_DONE=true;console.info('MAG_CAPTURE_DONE',window.MAG_EXPORT.length);
}catch(e){window.MAG_ERROR=String(e.stack||e);window.MAG_DONE=true;console.error(e)}'''
assert html.count(marker)==1;patched=root/'capture-landmarks.html';patched.write_text(html.replace(marker,hook,1))
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
with http.server.ThreadingHTTPServer(('127.0.0.1',0),handler) as server, sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=str(args.chromium.resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-gpu-sandbox'])
 page=browser.new_page(viewport={'width':960,'height':540});page.on('console',lambda msg:print('CONSOLE',msg.type,msg.text[:350],flush=True) if msg.type in ('error','warning') or 'MAG' in msg.text else None);page.on('pageerror',lambda err:print('PAGEERROR',str(err),flush=True));page.goto(f'http://127.0.0.1:{server.server_port}/'+patched.name,wait_until='load',timeout=150000);page.wait_for_function('window.MAG_DONE===true',timeout=180000);error=page.evaluate('window.MAG_ERROR||null');summary=page.evaluate('window.MAG_EXPORT.map(m=>({faces:m.ix.length/3,vertices:m.p.length/3,color:m.color,transparent:m.transparent,mapSize:m.map?.length||0}))');print('ERROR',error,'groups',len(summary),'faces',sum(m['faces'] for m in summary),flush=True);assert error is None and len(summary)==194
 (root/'landmarks-capture-summary.json').write_text(json.dumps(summary,indent=2));(root/'landmarks-capture.json').write_text(json.dumps(page.evaluate('window.MAG_EXPORT'),separators=(',',':')));browser.close()
