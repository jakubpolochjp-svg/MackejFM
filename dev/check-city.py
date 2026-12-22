"""City-wide WebGL comparison at the same local game time. Pass an output folder name."""
import json
import runpy
import shutil
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
qa = runpy.run_path(str(HERE / 'check-square.py'))
root = qa['ROOT']
out = qa['OUT'] / sys.argv[1]
out.mkdir(parents=True, exist_ok=True)
count=len(json.loads((root/'tools/square-import-registry.json').read_text())['models'])
html = (root / 'Frydek-Mistek.html').read_text()
marker = 'function polishMenuCamera(){'
assert html.count(marker) == 1
html = html.replace(marker, (HERE / 'square-route.js').read_text() + marker + '''
  window.squareRoute.entries=before=>{
    for(const mesh of FM_SQUARE_BLOCK.values()){
      const p=mesh.position;
      mesh.userData.entryY??=p.y;
      p.y=before?groundMesh(p.x,p.z):mesh.userData.entryY;
      mesh.updateMatrix();
    }
    POL.shadowKick=true;
  };
  if (window.squareRoute.pose) {
    const [x,z,tx,tz,eye=1.72,target=2.5]=window.squareRoute.pose;
    camera.position.set(x,groundMesh(x,z)+eye,z);
    camera.lookAt(tx,groundMesh(tx,tz)+target,tz);
    return;
  }
''')
# Freeze only the game date. Browser animation timing stays native.
html = html.replace('new Date(Date.now()+lighting.shift*3600000)', 'new Date("2026-12-21T15:30:00Z")')
with ThreadingHTTPServer(('127.0.0.1',0), qa['GameFiles']) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                 args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page = browser.new_page(viewport={'width':1080,'height':608}, timezone_id='UTC')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('**/Frydek-Mistek.html', lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=html))
    page.set_default_timeout(480000)

    page.on('console', lambda m: errors.append(m.text[:500]) if m.type=='error' and 'favicon' not in m.text and '404' not in m.text else None)
    quality='&q=0' if '--entries' in sys.argv else ''
    page.goto(f'http://127.0.0.1:{server.server_port}/Frydek-Mistek.html#squarebench=1&pilot=0{quality}',
              wait_until='domcontentloaded')
    page.wait_for_function("!document.querySelector('#menu').inert")
    page.add_style_tag(content='body > *:not(#stage){display:none!important}')
    data = {}
    shots = {
        'hrbitov':[2541,2029,2550,1944,56,0],
        'vstup':[2543,2009,2542,1995,1.7,1.4],
        'oddily':[2546,1996,2565,1964,10,1],
        'afrika':[1459,974,1440,1013,22,6],
        'centrum':[1180,1095,1080,1060,36,6],
        'ulice':[1165,1062.5,1080,1054,2.1,4],
        'zamecka':[1085,1038,1032,967,30,7],
        'anenska':[553,1638,555,1495,48,9],
        'mistek':[790,2260,695,2175,33,7],
        'riviera':[1688,2917,1510,2795,56,8],
        'panorama':[1340,1325,1020,1020,142,10],
        'vychod':[1175,1079,1182,1082,1.8,3],
        'jih':[1123,1095,1116,1106,1.65,2.1],
        'sever':[1110,1054,1114,1043,1.65,2.1],
        'brana':[1059,1057,1046,1052,1.65,2.1],
    }
    if '--cemetery' in sys.argv:
        shots = {k:shots[k] for k in ('hrbitov','vstup')}
        shots['oddily']=[2546,1996,2565,1964,10,1]
    if '--entries' in sys.argv:
        shots = {side+'-'+version:pose for side,pose in [
            ('jih',[1123,1095,1116,1106,1.65,2.1]),
            ('sever',[1110,1054,1114,1043,1.65,2.1]),
            ('brana',[1059,1057,1046,1052,1.65,2.1])
        ] for version in ('pred','po')}
    for name, pose in shots.items():
        if '--entries' in sys.argv:
            page.evaluate("before=>squareRoute.entries(before)", name.endswith('-pred'))
        page.evaluate('pose => {squareRoute.pose=pose}', pose)
        page.wait_for_function('x=>squareRoute.snapshot().position[0]===x', arg=pose[0])
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
        page.screenshot(path=out / (name+'.png'))
        data[name]=page.evaluate('({...squareRoute.snapshot(),...FM_RENDER_STATUS()})')
        print(name,data[name]['triangles'],data[name]['calls'], flush=True)
    (out/'city.json').write_text(json.dumps(dict(views=data,errors=errors),indent=2))
    browser.close()
    server.shutdown()
    assert not errors, errors
    for v in data.values():
        assert len(set(v['near']+v['far']))==count and not v['mismatch']
