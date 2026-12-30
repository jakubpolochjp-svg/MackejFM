"""Bake the original vehicle templates in an isolated blank page, without loading the entire city."""
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
source=(root/'Frydek-Mistek.html').read_text()
def section(start,end):
 a=source.index(start)
 return source[a:source.index(end,a)]
script=section('const t="160",e=', '\n{\nconst $ =')+'''
{
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
function texture(canvas){return new THREE.Texture(canvas)}
'''+section('function rng(seed)', 'const rand=rng(')+section('var TRN={','function trnGraphPath(')+section('function trnRR(','function trnInstance(')+Path(__file__).with_suffix('.js').read_text()+'\n}'
out=root/'outputs/gd07'
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
 page=browser.new_page()
 page.evaluate('()=>{'+script+'}')
 (out/'train.json').write_text(page.evaluate('dumpCity()'))
 browser.close()
