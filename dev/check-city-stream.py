"""Actual game WebGL QA of each lazy city model. Writes resumable per-cell results.

Usage: python dev/check-city-stream.py NAME [--cell NAME] [--limit N]
A cell is checked in the real renderer, not a separate GLB preview.
"""
import argparse,json,runpy,shutil,threading,sys
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
qa=runpy.run_path(str(here/'check-square.py'))
root=qa['ROOT']
args=argparse.ArgumentParser(description=__doc__)
args.add_argument('name');args.add_argument('--cell',action='append');args.add_argument('--limit',type=int)
a=args.parse_args()
out=qa['OUT']/a.name;out.mkdir(parents=True,exist_ok=True)
output=out/'stream-qa.json'
prior=json.loads(output.read_text()) if output.exists() else {'cells':{},'errors':[]}
registry=json.loads((root/'tools/city-stream-registry.json').read_text())['models']
plan=json.loads((root/'tools/staged-map-plan.json').read_text())['models']
expected={p['id']:p for p in plan}
html=(root/'Frydek-Mistek.html').read_text()
marker='function polishMenuCamera(){'
assert html.count(marker)==1
script=r'''
window.CityStreamQA={
  pose:null,
  inventory(){
    return {piers:FRYDA_PIERS,targets:FM_CITY_STREAM.targets.size,eager:FM_SQUARE_BLOCK.size+FM_ZAMECKA_ACTIVE.size,
      fallback:[...FM_CITY_STREAM.fallback].map(([id,objects])=>[id,objects.size]),
      colliderIds:[...new Set([...buckets.values()].flatMap(list=>list.map(b=>b[0])))],
      cells:[...FM_CITY_STREAM.cells.keys()],gl:renderer.capabilities.isWebGL2};
  },
  async cell(name){
    const c=FM_CITY_STREAM.cells.get(name);if(!c)throw Error('Missing cell '+name);
    const ok=await FM_CITY_STREAM.forceLoad(name);
    if(!ok)return {name,ok:false,reason:'cell failed to prepare'};
    const result=[];
    for(const id of c.ids){
      const m=FM_CITY_STREAM.active.get(id),l=m?.fmSquareLOD;
      if(!m||!l)throw Error('Missing detailed model '+id);
      const near=l.near,materials=Array.isArray(m.material)?m.material:[m.material];
      const used=[...new Set(near.groups.map(g=>g.materialIndex))];
      const color=near.attributes.color.array;
      const bounds=near.boundingSphere;
      const x=m.position.x,z=m.position.z,y=m.position.y;
      const eye=Math.max(2.2,Math.min(18,bounds.radius*.44));
      const d=Math.max(10,Math.min(78,bounds.radius*1.65+8));
      this.pose=[x+d,z+d,x,z,eye,Math.max(1,bounds.center.y)];
      camera.position.set(x+d,groundMesh(x+d,z+d)+eye,z+d);
      camera.lookAt(x,y+bounds.center.y,z);camera.updateMatrixWorld();
      POL.shadowKick=true;OUTER_CULL_AT=-Infinity;outerCull();
      // Force the near detail for this diagnostic frame; separately prove LOD.
      window.FMSquareBlock.selectLOD(m,0,2);
      renderer.render(scene,camera);
      const gl=renderer.getContext(),glError=gl.getError();
      const nearOk=m.geometry===l.near;
      window.FMSquareBlock.selectLOD(m,300*300,0);const farOk=m.geometry===l.far;
      window.FMSquareBlock.selectLOD(m,0,2);
      result.push({id,x,y,z,nearOk,farOk,visible:m.visible,parent:m.parent===scene,
        fallbackCount:Math.min(...FM_CITY_STREAM.mapIdsFor(id).map(k=>FM_CITY_STREAM.fallback.get(k)?.size||0)),
        fallbackHidden:FM_CITY_STREAM.mapIdsFor(id).every(k=>[...(FM_CITY_STREAM.fallback.get(k)||[])].every(o=>!o.visible)),
        groups:near.groups.length,groupsValid:used.every(i=>i<materials.length),
        colorFinite:color.every(v=>Number.isFinite(v)&&v>=0&&v<=1.00001),
        textures:materials.filter(mat=>mat.map).map(mat=>({w:mat.map.image?.width||0,h:mat.map.image?.height||0,
          loaded:mat.map.image?.complete!==false,space:mat.map.colorSpace})),
        triangles:near.index.count/3,lodTriangles:l.far.index.count/3,
        frameTriangles:renderer.info.render.triangles,glError});
    }
    const before=[...c.meshes.keys()];FM_CITY_STREAM.forceUnload(name);
    const restored=before.every(id=>!FM_CITY_STREAM.active.has(id)&&FM_CITY_STREAM.mapIdsFor(id).every(k=>[...(FM_CITY_STREAM.fallback.get(k)||[])].every(o=>o.visible)));
    return {name,ok:true,models:result,restored,active:FM_CITY_STREAM.active.size};
  }
};
'''
html=html.replace(marker,script+marker+r'''
  if(window.CityStreamQA.pose){
    const [x,z,tx,tz,eye=2.2,target=2.5]=window.CityStreamQA.pose;
    camera.position.set(x,groundMesh(x,z)+eye,z);camera.lookAt(tx,groundMesh(tx,tz)+target,tz);return;
  }
''')
html=html.replace('new Date(Date.now()+lighting.shift*3600000)','new Date("2026-12-21T15:30:00Z")')
with ThreadingHTTPServer(('127.0.0.1',0),qa['GameFiles']) as server,sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=browser.new_page(viewport={'width':720,'height':404},timezone_id='UTC')
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text[:500]) if m.type=='error' and 'favicon' not in m.text else None)
    page.route('**/Frydek-Mistek.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html))
    page.set_default_timeout(480000)
    page.goto(f'http://127.0.0.1:{server.server_port}/Frydek-Mistek.html#squarebench=1&pilot=0&citystreamqa=1',wait_until='domcontentloaded')
    page.wait_for_function("!document.querySelector('#menu').inert")
    page.add_style_tag(content='body > *:not(#stage){display:none!important}')
    inv=page.evaluate('CityStreamQA.inventory()');prior['inventory']=inv
    print('inventory',inv['targets'],inv['eager'],len(inv['fallback']),inv['gl'],flush=True)
    missing=set(p['id'] for p in plan if p['id'] in {v['id'] for v in registry.values()})-set(v[0] for v in inv['fallback'])
    prior['missingFallback']=sorted(missing)
    names=a.cell or [n for n in inv['cells'] if n not in prior['cells'] or not prior['cells'][n].get('passed')]
    if a.limit:names=names[:a.limit]
    for name in names:
        try:
            r=page.evaluate('name=>CityStreamQA.cell(name)',name)
            for m in r.get('models',[]):
                e=expected[m['id']]
                src=registry[e['modelId']]
                assert m['nearOk'] and m['farOk'] and m['visible'] and m['parent'] and m['groupsValid'] and m['colorFinite'],m
                assert m['fallbackCount'] and m['fallbackHidden'],m
                assert abs(m['x']-e['x'])<1e-5 and abs(m['z']-e['z'])<1e-5,m
                assert m['triangles']==src['nearTriangles'] and m['lodTriangles']==src['farTriangles'],m
                assert len(m['textures'])>=src['images'] and all(t['w']>0 and t['h']>0 and t['loaded'] for t in m['textures']),m
                assert not m['glError'] and m['frameTriangles']>0,m
            assert r['ok'] and r['restored'] and r['active']==0,r
            r['passed']=True
        except Exception as e:
            r={'name':name,'passed':False,'error':str(e)}
        prior['cells'][name]=r;prior['errors']=errors
        output.write_text(json.dumps(prior,ensure_ascii=False,indent=2))
        print(name,r.get('passed'),len(r.get('models',[])),r.get('error','')[:500],flush=True)
    browser.close();server.shutdown()
