"""Capture original public Na Pustkach 2026 terraces and source collision/height data."""
import argparse,pathlib,json
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--legacy-dir',type=pathlib.Path,required=True);parser.add_argument('--chromium',type=pathlib.Path,required=True);args=parser.parse_args();root=args.legacy_dir.resolve();html=(root/'Frydek-Mistek.html').read_text();marker='try {boot();} catch(error){fmLoadingFailure(error);}'
hook='''try {
  streetWorld();mkRoadIndex();const before=new Set(scene.children);
  FM_STREAM_CAPTURE='AUX.PUSTKY_PUBLIC';
  try{pusPark18();}finally{FM_STREAM_CAPTURE=null;}
  scene.updateMatrixWorld(true);
  window.PARK_META={blocks:PUS18.blocks,frame:PUS18,probes:[]};
  for(const u of [-4.,-2.,.5,4.,23.25,44.,46.,48.5,50.5])for(const v of [-2.,.5,3.8,5.5,9.,12.,16.2,18.3]){
    const p=pusPoint(u,v),floor=pusY(u,v);if(floor!=null)window.PARK_META.probes.push({u,v,pos:p,sourceY:floor,sourceGround:groundMesh(...p)});
  }
  window.MAG_EXPORT=[];
  for(const node of scene.children){if(before.has(node))continue;node.traverse(m=>{
    if(!m.isMesh||!m.geometry?.attributes?.position)return;
    const g=m.geometry,mat=m.material;if(Array.isArray(mat))return;
    for(let inst=0;inst<(m.isInstancedMesh?m.count:1);inst++){const transform=m.matrixWorld.clone();if(m.isInstancedMesh){const temp=new THREE.Matrix4();m.getMatrixAt(inst,temp);transform.multiply(temp);}
    const p=[],uv=[],n=[],vc=[],ix=g.index?Array.from(g.index.array):Array.from({length:g.attributes.position.count},(_,i)=>i),pa=g.attributes.position,na=g.attributes.normal,ta=g.attributes.uv,ca=g.attributes.color;
    for(let i=0;i<pa.count;i++){
      const v=new THREE.Vector3().fromBufferAttribute(pa,i).applyMatrix4(transform);p.push(v.x,v.y,v.z);
      if(na){const q=new THREE.Vector3().fromBufferAttribute(na,i),e=transform.elements;
      const a=[e[0],e[1],e[2]],b=[e[4],e[5],e[6]],c=[e[8],e[9],e[10]],cross=(r,s)=>[r[1]*s[2]-r[2]*s[1],r[2]*s[0]-r[0]*s[2],r[0]*s[1]-r[1]*s[0]];
      const x=cross(b,c),y=cross(c,a),z=cross(a,b),det=a[0]*x[0]+a[1]*x[1]+a[2]*x[2],sgn=det<0?-1:1;
      const nn=[(q.x*x[0]+q.y*y[0]+q.z*z[0])*sgn,(q.x*x[1]+q.y*y[1]+q.z*z[1])*sgn,(q.x*x[2]+q.y*y[2]+q.z*z[2])*sgn],l=Math.hypot(...nn)||1;n.push(...nn.map(v=>v/l));}else n.push(0,1,0);
      if(ta)uv.push(ta.getX(i),ta.getY(i));else uv.push(0,0);if(ca&&mat.vertexColors)vc.push(ca.getX(i),ca.getY(i),ca.getZ(i));
    }
    let map=null;try{if(mat.map?.image?.toDataURL)map=mat.map.image.toDataURL('image/png')}catch(e){}
    window.MAG_EXPORT.push({group:node.name||"",origin:node.position.toArray(),p,n,uv,ix,vc,roughness:mat.roughness??.84,metallic:mat.metalness??0,color:mat.color?.toArray()||[1,1,1],transparent:!!mat.transparent,opacity:mat.opacity??1,map});}
  });}
  window.MAG_DONE=true;console.info('MAG_CAPTURE_DONE',window.MAG_EXPORT.length);
}catch(e){window.MAG_ERROR=String(e.stack||e);window.MAG_DONE=true;console.error(e)}'''
assert html.count(marker)==1;patched=root/'capture-zamecke-pustky.html';patched.write_text(html.replace(marker,hook,1))
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=str(args.chromium.resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--allow-file-access-from-files','--disable-gpu-sandbox'])
 page=browser.new_page(viewport={'width':960,'height':540});page.on('console',lambda msg:print('CONSOLE',msg.type,msg.text[:350],flush=True) if msg.type in ('error','warning') or 'MAG' in msg.text else None);page.on('pageerror',lambda err:print('PAGEERROR',str(err),flush=True));page.goto(patched.as_uri(),wait_until='load',timeout=150000);page.wait_for_function('window.MAG_DONE===true',timeout=180000);error=page.evaluate('window.MAG_ERROR||null');summary=page.evaluate('window.MAG_EXPORT.map(m=>({faces:m.ix.length/3,vertices:m.p.length/3,color:m.color,transparent:m.transparent,mapSize:m.map?.length||0}))');print('ERROR',error,'groups',len(summary),'faces',sum(m['faces'] for m in summary),flush=True);assert error is None and len(summary)>20
 (root/'zamecke-pustky-meta.json').write_text(json.dumps(page.evaluate('window.PARK_META'),indent=2));(root/'zamecke-pustky-capture-summary.json').write_text(json.dumps(summary,indent=2));(root/'zamecke-pustky-capture.json').write_text(json.dumps(page.evaluate('window.MAG_EXPORT'),separators=(',',':')));browser.close()
