"""Diagnostic street views using the actual game renderer and collision index."""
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
html = (root / 'Frydek-Mistek.html').read_text()
marker = 'function polishMenuCamera(){'
assert html.count(marker) == 1
html = html.replace(marker, (HERE / 'square-route.js').read_text() + marker + '''
  if (window.squareRoute.pose) {
    const [x,z,tx,tz,eye=1.72,target=2.5]=window.squareRoute.pose;
    camera.position.set(x,groundMesh(x,z)+eye,z);
    camera.lookAt(tx,groundMesh(tx,tz)+target,tz);
    return;
  }
''')
# Freeze only the game date. Browser animation timing stays native.
html = html.replace('new Date(Date.now()+lighting.shift*3600000)', 'new Date("2026-12-21T13:00:00Z")')
# Software WebGL can take seconds per frame. Keep the simulation running
# and render periodic samples while driving. Never use this mode for FPS.
if '--sampled' in sys.argv:
    marker = 'renderer.render(scene,camera);requestAnimationFrame(frame);'
    assert html.count(marker) == 1
    html = html.replace(marker, """if(!state.driving||window.squareRoute.result||POL.frameNo%40===0)
      renderer.render(scene,camera);
    requestAnimationFrame(frame);""")
with ThreadingHTTPServer(('127.0.0.1',0), qa['GameFiles']) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                 args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page = browser.new_page(viewport={'width':960,'height':540}, timezone_id='UTC')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('**/Frydek-Mistek.html', lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=html))
    page.set_default_timeout(480000)
    page.goto(f'http://127.0.0.1:{server.server_port}/Frydek-Mistek.html#squarebench=1&pilot=0&squaregfx2=1&squaregfx5=1')
    page.wait_for_function("!document.querySelector('#menu').inert")
    page.add_style_tag(content='body > *:not(#stage){display:none!important}')
    data = page.evaluate('squareRoute.scan()')
    views = {}
    for name, pose in [('east',[1165,1062.5,1080,1054]),('island',[1149,1070,1120,1073]),
                       ('west',[1080,1054,1165,1062.5]),('return',[1165,1062.5,1080,1054])]:
        page.evaluate('pose => {squareRoute.pose=pose}', pose)
        page.wait_for_function('x=>squareRoute.snapshot().position[0]===x', arg=pose[0])
        page.screenshot(path=out / (name+'.png'))
        views[name] = page.evaluate('squareRoute.snapshot()')
    for name, pose in [('bench',[1125,1060,1123.65,1063.16,.65,.38]),
                       ('fountain',[1138,1073,1132,1070,1.45,1.1])]:
        page.evaluate('pose => {squareRoute.pose=pose}', pose)
        page.wait_for_function('x=>squareRoute.snapshot().position[0]===x', arg=pose[0])
        page.screenshot(path=out / (name+'.png'))
    page.evaluate('squareRoute.drive()')
    page.wait_for_function('squareRoute.result', timeout=180000)
    drive = page.evaluate('squareRoute.result')
    page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
    page.screenshot(path=out / 'drive.png')
    data.update(views=views, errors=errors, drive=drive)
    (out / 'route.json').write_text(json.dumps(data,indent=2))
    browser.close()
    server.shutdown()
    assert not errors and not data['blocked'], (errors, data['blocked'])
    shadows = drive['shadows']
    assert shadows['batch'] != shadows['dynamic'], shadows
    assert shadows['pad'] != shadows['batch'], shadows
    assert drive['stopped'] and 25 <= drive['travel'] <= 60, drive['travel']
    assert all(abs(p['z'] - (1054 + (p['x']-1080)*.10)) < 1 for p in drive['steps'])
    for v in views.values():
        ids = v['far'] + v['near']
        assert len(ids) == len(set(ids)) == 132 and not v['mismatch'], v['mismatch']
    assert set(views['east']['far']) ^ set(views['west']['far'])
