"""Capture the old HTML Mistek square exterior furnishings from the original scene."""
import argparse,pathlib,json
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--legacy-dir',type=pathlib.Path,required=True);parser.add_argument('--chromium',type=pathlib.Path,required=True);args=parser.parse_args();root=args.legacy_dir.resolve();html=(root/'Frydek-Mistek.html').read_text();marker='try {boot();} catch(error){fmLoadingFailure(error);}'
hook='''try {
 streetWorld();mkRoadIndex();
 window.WEST_PASS=sqVaultPlan().map(p=>({id:p.id,ring:p.ring,bays:p.spans.map(b=>{const u=b.mid,depth=p.dep(u),mid=(depth+p.f.recess)/2;return {u,entry:p.at(u,-.8),inside:p.at(u,mid),front:p.at(u,0),free:sqVaultFoot(...p.at(u,mid)),width:b.w*p.r.L};}),samples:Array.from({length:25},(_,j)=>{const u=j/24,depth=p.dep(u),mid=(depth+p.f.recess)/2,pos=p.at(u,mid);return {u,pos,free:sqVaultFoot(...pos)};})}));
 window.CONNECTOR_PASS=outerPassages().filter(p=>p.way===48246464);window.CONNECTOR_FREE=Array.from({length:29},(_,i)=>{const a=[646.25,2264.06],b=[659.65,2286.68],t=.5+i/56,p=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];return {p,free:outerFreeAt(...p),ground:groundMesh(...p)};});window.MAG_DONE=true;
}catch(e){window.MAG_ERROR=String(e.stack||e);window.MAG_DONE=true;}'''
assert html.count(marker)==1;patched=root/'capture-trzni24-passage-meta.html';patched.write_text(html.replace(marker,hook,1))
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=str(args.chromium.resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--allow-file-access-from-files','--disable-gpu-sandbox'])
 page=browser.new_page(viewport={'width':960,'height':540});page.goto(patched.as_uri(),wait_until='load',timeout=150000);page.wait_for_function('window.MAG_DONE===true',timeout=180000)
 error=page.evaluate('window.MAG_ERROR||null');assert error is None,error
 routes=page.evaluate('window.WEST_PASS');assert len(routes)==12
 (root/'trzni24-passage-meta.json').write_text(json.dumps({'passages':page.evaluate('window.CONNECTOR_PASS'),'samples':page.evaluate('window.CONNECTOR_FREE')},indent=2));print('source public connector metadata');browser.close()
