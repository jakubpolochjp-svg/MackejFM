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
const camera=new THREE.PerspectiveCamera(65,2,.1,900),groundMesh=()=>0,OUTER_CULL=[],parkedFleet=new Map();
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
""" + section('const CITY_AIR_GLSL=', 'let renderer;') + """
scene.remove(sky);
scene.fog.color.set(0xffffff);
const wall=new THREE.Mesh(new THREE.PlaneGeometry(600,600),new THREE.MeshBasicMaterial({color:0}));
scene.add(wall);
const pixel=new Uint8Array(4);
function probe(h,yaw,range,density=.006){
 camera.position.set(0,h,0);
 camera.rotation.set(0,yaw,0);
 wall.position.set(0,h,-range);
 scene.fog.density=density;
 renderer.render(scene,camera);
 const pt=wall.position.clone().project(camera);
 gl.readPixels(Math.floor(128*(1+pt.x)),64,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
 return pixel[0];
}
return {results,heights:[5,40,80].map(h=>probe(h,0,145)),
        rotated:probe(40,.65,145),near:probe(5,0,8),
        map:[5,80].map(h=>probe(h,0,145,.00013))};
}"""
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=browser.new_page()
    result=page.evaluate(code)
    print(result)
    rows=result['results']
    low,hill,high=result['heights']
    assert low>hill>high>0 and abs(result['rotated']-hill)<=2
    assert result['near']<=2 and result['map'][0]==result['map'][1]
    assert len(rows)==6 and all(not row[-1] for row in rows)
    browser.close()
