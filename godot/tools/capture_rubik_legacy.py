import pathlib,json,sys,time,argparse
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description="Capture actual legacy HTML Rubikova mesh batches from an isolated local copy")
parser.add_argument("--legacy-dir",type=pathlib.Path,required=True);parser.add_argument("--chromium",type=pathlib.Path,required=True);args=parser.parse_args();root=args.legacy_dir.resolve()
p=root/'Frydek-Mistek.html';html=p.read_text();marker='try {boot();} catch(error){fmLoadingFailure(error);}'
hook='''
window.RUBIK_EXPORT=[];window.RUBIK_PHASE='';
function rubikCaptureBatch(p,uv,material,origin){
 if(!window.RUBIK_PHASE||!p.length)return;
 const verts=[],tex=[];
 for(let i=0,v=0;i<p.length;i+=9,v+=6){
  const cx=(p[i]+p[i+3]+p[i+6])/3,cz=(p[i+2]+p[i+5]+p[i+8])/3;
  if(window.RUBIK_PHASE==='street'&&(cx<1410||cx>1860||cz<1260||cz>1510))continue;
  verts.push(...p.slice(i,i+9));tex.push(...uv.slice(v,v+6));
 }
 if(!verts.length)return;
 const m={phase:window.RUBIK_PHASE,origin,colour:material.color?material.color.toArray():[1,1,1],emissive:material.emissive?material.emissive.toArray():[0,0,0],opacity:material.opacity??1,transparent:!!material.transparent,map:null,p:verts,uv:tex};
 try{if(material.map?.image?.toDataURL)m.map=material.map.image.toDataURL('image/jpeg',.88)}catch(e){}
 window.RUBIK_EXPORT.push(m);
}
'''
# capture function declarations are hoisted; inject at batch creation/render sites
old='function batch(material) {\n  const p=[],uv=[],cityParts=new Map();'
assert html.count(old)==1
html=html.replace(old,old+"\n  const rubikOrigin=(new Error().stack||'').split('\\n').slice(1,4).join(' | ');",1)
old='      if(!p.length)return;\n      if(arrEligible(material))'
assert html.count(old)==1
html=html.replace(old,"      if(!p.length)return;\n      rubikCaptureBatch(p,uv,material,rubikOrigin);\n      if(arrEligible(material))",1)
# Cut expensive full-game boot, employ genuine predecessor routines directly.
assert html.count(marker)==1
html=html.replace(marker,hook+'''try{window.RUBIK_PHASE='street';streetWorld();window.RUBIK_PHASE='rubik';buildRubikInterchange();window.RUBIK_PHASE='';window.RUBIK_DONE=true;console.info('RUBIK_EXPORT_DONE',window.RUBIK_EXPORT.length);}catch(e){window.RUBIK_ERROR=String(e.stack||e);console.error(e);window.RUBIK_DONE=true;}''',1)
patched=root/'capture-rubik.html';patched.write_text(html)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=str(args.chromium.resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--allow-file-access-from-files','--disable-gpu-sandbox'])
 page=browser.new_page(viewport={'width':960,'height':540})
 page.on('console',lambda msg:print('CONSOLE',msg.type,msg.text[:350],flush=True) if msg.type in ('error','warning') or 'RUBIK' in msg.text else None)
 page.on('pageerror',lambda err:print('PAGEERROR',str(err),flush=True));print('opening',patched,flush=True)
 page.goto(patched.as_uri(),wait_until='load',timeout=150000)
 page.wait_for_function('window.RUBIK_DONE===true',timeout=180000)
 error=page.evaluate('window.RUBIK_ERROR||null');summary=page.evaluate('window.RUBIK_EXPORT.map(m=>({phase:m.phase,origin:m.origin,colour:m.colour,emissive:m.emissive,faces:m.p.length/9,mapSize:m.map?.length||0}))');print('ERROR',error,'SUMMARY',json.dumps(summary),flush=True)
 (root/'rubik-capture-summary.json').write_text(json.dumps(summary,indent=2));captures=[]
 for i in range(len(summary)):
  o=page.evaluate('(i)=>window.RUBIK_EXPORT[i]',i);(root/f'capture-{i:03}.json').write_text(json.dumps(o,separators=(',',':')))
 browser.close()
