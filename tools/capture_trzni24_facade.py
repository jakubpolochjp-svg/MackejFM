"""Capture the old HTML Mistek square exterior furnishings from the original scene."""
import argparse,pathlib,json
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--legacy-dir',type=pathlib.Path,required=True);parser.add_argument('--chromium',type=pathlib.Path,required=True);args=parser.parse_args();root=args.legacy_dir.resolve();html=(root/'Frydek-Mistek.html').read_text();marker='try {boot();} catch(error){fmLoadingFailure(error);}'
hook='''try {
  streetWorld();mkRoadIndex();const before=new Set(scene.children);window.SQUARE_CAPTURE_IDS=new Set([47636591]);
  cityFallbackTag=function(id,o){o.userData.captureOwner=id;};
  const O=outerData(),BB=outerBuilder(),id=47636591,src=O.b.find(q=>q[5]===id);if(!src)throw Error('missing source owner');
  const hv=mkHash(id),wall=MK_PALETTE[Math.floor(hv*MK_PALETTE.length)];
  const style={base:wall,edge:'#f3eee2',plinth:'#7c7168',frame:'#f4f1e8',glass:'#5d7480',shopGlass:'#7f9ea9',shop:'auto',arcade:mkHash(id+13)>.72,shutters:mkHash(id+5)>.9?'#6b4a3a':null,awning:['#a33d36','#3d6e57','#c79b3c','#34506f','#ffffff'],sign:['#e8e0cf','#2c3f52','#6b2d2a','#c9a23a','#3f6b52']};
  FM_STREAM_CAPTURE='OB.47636591';mkFacade(BB,src,style);FM_STREAM_CAPTURE=null;BB.render({pl:new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1})});scene.updateMatrixWorld(true);
  window.MAG_EXPORT=[];
  for(const node of scene.children){if(before.has(node)||!node.userData.captureOwner)continue;node.traverse(m=>{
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
    window.MAG_EXPORT.push({owner:node.userData.captureOwner,group:node.name||"",origin:node.position.toArray(),p,n,uv,ix,vc,roughness:mat.roughness??.84,metallic:mat.metalness??0,color:mat.color?.toArray()||[1,1,1],transparent:!!mat.transparent,opacity:mat.opacity??1,map});}
  });}
  window.MAG_DONE=true;console.info('MAG_CAPTURE_DONE',window.MAG_EXPORT.length);
}catch(e){window.MAG_ERROR=String(e.stack||e);window.MAG_DONE=true;console.error(e)}'''
assert html.count(marker)==1
loop='for(const [fr,h10,pitched,tint,name,id] of O.b){'
assert html.count(loop)==1
html=html.replace(loop,loop+'if(window.SQUARE_CAPTURE_IDS&&!window.SQUARE_CAPTURE_IDS.has(id))continue;',1)
end='BB.render(bMats);\n  outerPassageGeometry(PASS);'
# Python script literal newline escaped
assert html.count(end)==1
html=html.replace(end,'BB.render(bMats);if(window.SQUARE_CAPTURE_IDS)return;\n  outerPassageGeometry(PASS);',1)
patched=root/'capture-trzni24-facade.html';patched.write_text(html.replace(marker,hook,1))
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=str(args.chromium.resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--allow-file-access-from-files','--disable-gpu-sandbox'])
 page=browser.new_page(viewport={'width':960,'height':540});page.on('console',lambda msg:print('CONSOLE',msg.type,msg.text[:350],flush=True) if msg.type in ('error','warning') or 'MAG' in msg.text else None);page.on('pageerror',lambda err:print('PAGEERROR',str(err),flush=True));page.goto(patched.as_uri(),wait_until='load',timeout=150000);page.wait_for_function('window.MAG_DONE===true',timeout=180000);error=page.evaluate('window.MAG_ERROR||null');summary=page.evaluate('window.MAG_EXPORT.map(m=>({faces:m.ix.length/3,vertices:m.p.length/3,color:m.color,transparent:m.transparent,mapSize:m.map?.length||0}))');print('ERROR',error,'groups',len(summary),'faces',sum(m['faces'] for m in summary),flush=True);assert error is None and len(summary)>0
 (root/'trzni24-facade-capture-summary.json').write_text(json.dumps(summary,indent=2));(root/'trzni24-facade-capture.json').write_text(json.dumps(page.evaluate('window.MAG_EXPORT'),separators=(',',':')));browser.close()
