"""Render both game skies in isolation. Uncovered pixels retain zero alpha."""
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
const scene=new THREE.Scene(),POL={uTime:{value:0},quality:0},state={mode:false},FM_CITY_STREAM=null,cityLook=true;
scene.fog=new THREE.FogExp2(0x8899aa,.001);
const camera=new THREE.PerspectiveCamera(65,2,.1,900),groundMesh=()=>0,OUTER_CULL=[];
const renderer=new THREE.WebGLRenderer({alpha:true});
renderer.setSize(256,128);
camera.rotation.x=.25;
""" + section('const sky = new THREE.Mesh', 'function texture(img') + section('const POL_SKY_FRAG=', '// water shimmer') + section('const FM167_RANGE={','// split the old merged') + """
const gl=renderer.getContext(),buffer=new Uint8Array(256*128*4),results=[];
for(let pass=0;pass<2;pass++){
 if(pass)polishSky();
 for(const q of [0,1,2]){
  POL.quality=q;outerCull();
  renderer.render(scene,camera);
  gl.readPixels(0,0,256,128,gl.RGBA,gl.UNSIGNED_BYTE,buffer);
  results.push([pass,q,camera.far,buffer.filter((v,i)=>i%4===3&&v===0).length]);
 }
}
return results;
}"""
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=browser.new_page()
    rows=page.evaluate(code)
    print(rows)
    assert len(rows)==6 and all(not row[-1] for row in rows)
    browser.close()
