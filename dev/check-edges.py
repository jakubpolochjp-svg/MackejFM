"""Smoke-test medium AA against the same embedded Three build as the game."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / 'Frydek-Mistek.html').read_text()


def section(start, end):
    return html[html.index(start):html.index(end, html.index(start))]


code = """() => {
{""" + section('const t="160"', '\n{\nconst $ =') + """
window.THREE=THREE;
}
const renderer=new THREE.WebGLRenderer({antialias:false});
const camera=new THREE.PerspectiveCamera(),canvas=renderer.domElement;
const POL={quality:1},nativeAA=false;
""" + section('let edgePass;', 'function frame(now)') + """
const gl=renderer.getContext(),results=[];
for(const [w,h,q] of [[232,144,1],[144,80,1],[144,80,0],[144,80,2]]){
  renderer.setSize(w,h);
  renderer.setClearColor(0x3569be);
  renderer.clear();
  const read=()=>{const p=new Uint8Array(4);gl.readPixels(50,50,1,1,gl.RGBA,gl.UNSIGNED_BYTE,p);return [...p];};
  const before=read(),calls=renderer.info.render.calls;
  POL.quality=q;cityEdges();
  const after=read();
  results.push([w,h,q,gl.getError(),renderer.info.render.calls-calls,before,after,edgePass.uniforms.frameMap.value.image.width]);
}
return results;
}"""
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                 args=['--enable-unsafe-swiftshader', '--use-angle=swiftshader'])
    page = browser.new_page()
    errors = []
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    results = page.evaluate(code)
    browser.close()
    print(results)
    assert not errors, errors
    for w, h, q, error, calls, before, after, width in results:
        assert not error and calls == int(q == 1) and before == after and w == width
