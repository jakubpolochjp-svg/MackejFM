"""Actual WebGL visual comparison of streamed cell detail vs its own fallback, on documented QA cameras only."""
import json,sys,runpy,threading,shutil
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
qa=runpy.run_path(str(here/'check-square.py'));root=qa['ROOT'];out=qa['OUT']/sys.argv[1];out.mkdir(parents=True,exist_ok=True)
views={
 '2853':('OB.91730347',[2173.9981111039747,554.269697418673,2183.6594995405644,566.2997870711106,4.8,3.2]),
 '2724':('OB.91730789',[2345.154255786541,826.1785079569534,2357.6270644932747,833.9966048419351,4.8,3.2]),
 '2859':('OB.91730657',[2346.2681376742,884.6915044913297,2355.968306388018,873.1407236144662,4.8,3.2]),
 '2808':('OB.91730376',[2419.1030914946086,944.5986989356238,2409.670380298157,956.7622789679715,4.8,3.2]),
 '2879':('OB.91730371',[2433.9945294504355,956.1468314067909,2421.5240999442076,972.2275810637726,4.8,3.2]),
 '2742':('OB.91730152',[2391.159764647361,922.3908046615622,2383.1436474215157,931.9362482812274,4.8,3.2]),
 '1873':('OB.91730629',[2429.8261368889503,952.9142927067238,2439.4922076134426,940.4497931151409,4.8,3.2]),
 'garage':('OB.91730786',[2437.0401356378966,958.5086626693017,2429.517452004681,968.2092421236019,4.8,2.4])
}
html=(root/'Frydek-Mistek.html').read_text();marker='function polishMenuCamera(){';assert html.count(marker)==1
script=r'''
window.VisualCellQA={
 pose:null,
 setPose(p){this.pose=p;this.render()},
 render(){
 const [x,z,tx,tz,eye,target]=this.pose;
 camera.position.set(x,groundMesh(x,z)+eye,z);
 camera.lookAt(tx,groundMesh(tx,tz)+target,tz);
 camera.updateMatrixWorld();OUTER_CULL_AT=-Infinity;outerCull();renderer.render(scene,camera);
 return renderer.getContext().getError()
 },
 status(id){const m=FM_CITY_STREAM.active.get(id),f=[...(FM_CITY_STREAM.fallback.get(id)||[])];return {active:!!m,fallback:f.length,visibleFallback:f.filter(o=>o.visible).length,activeVisible:!!m?.visible,error:this.render(),triangles:renderer.info.render.triangles}},
 async load(id){const c=[...FM_CITY_STREAM.cells.values()].find(c=>c.ids.includes(id));if(!c)throw Error('Missing cell '+id);if(!await FM_CITY_STREAM.forceLoad(c.name))throw Error('Cannot load '+c.name);this.render();return c.name},
 unload(name){FM_CITY_STREAM.forceUnload(name);this.render();return FM_CITY_STREAM.active.size}
};
'''
html=html.replace(marker,script+marker+r'''
 if(window.VisualCellQA.pose){
  const [x,z,tx,tz,eye,target]=window.VisualCellQA.pose;camera.position.set(x,groundMesh(x,z)+eye,z);camera.lookAt(tx,groundMesh(tx,tz)+target,tz);return;
 }
''').replace('new Date(Date.now()+lighting.shift*3600000)','new Date("2026-12-21T15:30:00Z")')
with ThreadingHTTPServer(('127.0.0.1',0),qa['GameFiles']) as server,sync_playwright() as pw:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 page=browser.new_page(viewport={'width':480,'height':270},timezone_id='UTC');errors=[]
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text[:500]) if m.type=='error' and 'favicon' not in m.text and '404' not in m.text else None)
 page.route('**/Frydek-Mistek.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html));page.set_default_timeout(480000)
 page.goto(f'http://127.0.0.1:{server.server_port}/Frydek-Mistek.html#squarebench=1&pilot=0&citystreamqa=1',wait_until='domcontentloaded')
 page.wait_for_function("!document.querySelector('#menu').inert")
 page.add_style_tag(content='body > *:not(#stage){display:none!important}')
 results={}
 for k,(id,pose) in views.items():
  page.evaluate('p=>VisualCellQA.setPose(p)',pose)
  before=page.evaluate('id=>VisualCellQA.status(id)',id)
  assert not before['active'] and before['fallback']>0 and before['visibleFallback']>0 and before['error']==0,before
  page.screenshot(path=out/(k+'-fallback.png'),timeout=30000)
  cell=page.evaluate('id=>VisualCellQA.load(id)',id)
  after=page.evaluate('id=>VisualCellQA.status(id)',id)
  assert after['active'] and after['activeVisible'] and after['fallback']>0 and after['visibleFallback']==0 and after['error']==0,after
  page.screenshot(path=out/(k+'-detail.png'),timeout=30000)
  assert page.evaluate('c=>VisualCellQA.unload(c)',cell)==0
  restored=page.evaluate('id=>VisualCellQA.status(id)',id)
  assert not restored['active'] and restored['visibleFallback']>0 and restored['error']==0,restored
  results[k]=dict(id=id,pose=pose,cell=cell,before=before,after=after,restored=restored)
  (out/'visual.json').write_text(json.dumps(dict(views=results,errors=errors),indent=2));print(k,cell,'PASS',flush=True)
 assert not errors,errors
 browser.close();server.shutdown()
