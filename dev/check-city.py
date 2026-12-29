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
prime_pose=next((json.loads(v.split('=',1)[1]) for v in sys.argv if v.startswith('--qa-prime-pose=')),None)
prime_script='' if prime_pose is None else 'window.squareRoute.pose='+json.dumps(prime_pose)+';\n'
assert html.count(marker) == 1
html = html.replace(marker, (HERE / 'square-route.js').read_text() + prime_script + marker + '''
  window.squareRoute.grade=()=>{
    const result={};
    for(const [id,m] of [...FM_SQUARE_BLOCK,...FM_ZAMECKA_ACTIVE]){
      const {x,y,z}=m.position;
      const p=m.geometry.attributes.position, a=[];
      for(let i=0;i<p.count;i++){
        const dy=p.getY(i);
        if(dy>3)continue;
        const X=x+p.getX(i),Z=z+p.getZ(i);
        a.push(i,Math.round((y+dy-groundMesh(X,Z))*1000));
      }
      const edge=OLD_TOWN_SKIRTS[id]?.[1]||[];
      const bottom=edge.map(i=>y+p.getY(i)-groundMesh(x+p.getX(i),z+p.getZ(i)));
      result[id]={x,y,z,a,bottom};
    }
    return result;
  };
  window.squareRoute.setQuality=q=>polishSetQuality(q,true);
  window.squareRoute.eagerQA=(ids)=>ids.map(id=>{
    const mesh=FM_SQUARE_BLOCK.get(id),lod=mesh?.fmSquareLOD;
    if(!mesh||!lod)throw Error('Missing eager model '+id);
    const g=lod.near,mats=Array.isArray(mesh.material)?mesh.material:[mesh.material],p=mesh.position;
    const d=Math.max(10,Math.min(78,g.boundingSphere.radius*1.65+8)),eye=Math.max(2.2,Math.min(18,g.boundingSphere.radius*.44));
    camera.position.set(p.x+d,groundMesh(p.x+d,p.z+d)+eye,p.z+d);
    camera.lookAt(p.x,p.y+g.boundingSphere.center.y,p.z);camera.updateMatrixWorld();OUTER_CULL_AT=-Infinity;outerCull();
    window.FMSquareBlock.selectLOD(mesh,0,2);renderer.render(scene,camera);
    const near=mesh.geometry===lod.near,glError=renderer.getContext().getError();
    window.FMSquareBlock.selectLOD(mesh,300*300,0);const far=mesh.geometry===lod.far;
    window.FMSquareBlock.selectLOD(mesh,0,2);
    return {id,x:p.x,y:p.y,z:p.z,near,far,parent:mesh.parent===scene,visible:mesh.visible,glError,
      finite:g.attributes.color.array.every(v=>Number.isFinite(v)&&v>=0&&v<=1.00001),
      groups:g.groups.every(v=>v.materialIndex<mats.length),triangles:g.index.count/3};
  });
  window.squareRoute.targetQA=(id)=>{
    const m=FM_CITY_STREAM.active.get(id),l=m?.fmSquareLOD;
    if(!m||!l)throw Error('Missing detailed model '+id);
    const near=l.near,mats=Array.isArray(m.material)?m.material:[m.material],p=m.position;
    const activeBefore=m.geometry===l.near||m.geometry===l.far;
    window.FMSquareBlock.selectLOD(m,0,2);const nearOk=m.geometry===l.near;
    window.FMSquareBlock.selectLOD(m,300*300,0);const farOk=m.geometry===l.far;
    window.FMSquareBlock.selectLOD(m,0,2);
    return {id,x:p.x,y:p.y,z:p.z,nearOk,farOk,activeBefore,parent:m.parent===scene,visible:m.visible,
      colorFinite:near.attributes.color.array.every(v=>Number.isFinite(v)&&v>=0&&v<=1.00001),
      uvFinite:near.attributes.uv.array.every(Number.isFinite),
      groupsValid:near.groups.every(g=>g.materialIndex<mats.length),triangles:near.index.count/3,lodTriangles:l.far.index.count/3,
      textures:mats.filter(mat=>mat.map).map(mat=>({w:mat.map.image?.width||0,h:mat.map.image?.height||0,loaded:mat.map.image?.complete!==false,space:mat.map.colorSpace})),
      fallbackCount:FM_CITY_STREAM.fallback.get(id)?.size||0,
      fallbackHidden:[...(FM_CITY_STREAM.fallback.get(id)||[])].every(o=>!o.visible),
      gl:renderer.capabilities.isWebGL2,glError:renderer.getContext().getError()};
  };
  window.squareRoute.cycleCell=async id=>{
    const c=[...FM_CITY_STREAM.cells.values()].find(c=>c.ids.includes(id));
    if(!c||!FM_CITY_STREAM.isActive(id))throw Error('Missing active cell for fallback test '+id);
    FM_CITY_STREAM.forceUnload(c.name);
    const restored=c.ids.map(id=>({id,active:FM_CITY_STREAM.isActive(id),
      count:FM_CITY_STREAM.fallback.get(id)?.size||0,
      visible:[...(FM_CITY_STREAM.fallback.get(id)||[])].every(o=>o.visible)}));
    const ok=await FM_CITY_STREAM.forceLoad(c.name);
    const reload=c.ids.map(id=>({id,active:FM_CITY_STREAM.isActive(id),
      hidden:[...(FM_CITY_STREAM.fallback.get(id)||[])].every(o=>!o.visible)}));
    return {name:c.name,restored,reload,ok};
  };
  window.squareRoute.fallbackQA=(ids)=>ids.map(id=>({id,active:FM_CITY_STREAM.isActive(id),count:FM_CITY_STREAM.fallback.get(id)?.size||0,
    restored:[...(FM_CITY_STREAM.fallback.get(id)||[])].every(o=>o.visible)}));
  window.squareRoute.stream=()=>{const active=FM_CITY_STREAM?.active||new Map();
    const wrong=[];for(const [id,m] of active){const l=m.fmSquareLOD;
      if(!m.parent||!OUTER_CULL.some(e=>e.o===m)||m.geometry!==(l.active?l.far:l.near)||
        FM_CITY_STREAM.mapIdsFor(id).some(key=>[...(FM_CITY_STREAM.fallback.get(key)||[])].some(o=>o.visible)))wrong.push(id);}
    return {active:[...active.keys()],loading:FM_CITY_STREAM?.loading||0,wrong};
  };
  window.squareRoute.fronts=()=>[...FM_SQUARE_BLOCK].filter(([id,m])=>m.name.includes('Zámecké nám.')).map(([id,m])=>{
    const {x,y,z}=m.position;
    return {id,name:m.name,y,lift:y-groundMesh(x,z),matrixY:m.matrixWorld.elements[13]};
  });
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
if '--light-cycle' in sys.argv:
    assert '--night' not in sys.argv and '--fronts' not in sys.argv
    html=html.replace('new Date("2026-12-21T15:30:00Z")',
                      'new Date(window.qaTime || "2026-12-21T15:30:00Z")')
    html=html.replace('lighting.night+=(target-lighting.night)*(1-Math.exp(-dt*2.4));','lighting.night=target;')
if '--night' in sys.argv:
    html=html.replace('2026-12-21T15:30:00Z','2026-12-22T21:16:00Z')
    # Skip the initial sunset transition to compare the same fully dark frame.
    html=html.replace('lighting.night+=(target-lighting.night)*(1-Math.exp(-dt*2.4));','lighting.night=target;')
if '--day-check' in sys.argv and '--night' in sys.argv:
    html=html.replace('new Date("2026-12-22T21:16:00Z")',
                      'new Date(window.qaDay?"2026-12-22T13:00:00Z":"2026-12-22T21:16:00Z")')
with ThreadingHTTPServer(('127.0.0.1',0), qa['GameFiles']) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    qa_args=['--enable-unsafe-swiftshader','--use-angle=swiftshader']
    if '--qa-gc-before-shots' in sys.argv: qa_args.append('--js-flags=--expose-gc')
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'),args=qa_args)
    qa_viewport=({'width':320,'height':180} if '--qa-mini-viewport' in sys.argv else
                 {'width':480,'height':270} if '--qa-tiny-viewport' in sys.argv else
                 {'width':720,'height':404} if '--qa-small-viewport' in sys.argv else {'width':1080,'height':608})
    page = browser.new_page(viewport=qa_viewport, timezone_id='UTC')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('**/Frydek-Mistek.html', lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=html))
    reference=next((v.split('=',1)[1] for v in sys.argv if v.startswith('--catalog-reference=')),None)
    if reference:
        catalog_body=Path(reference).read_text(encoding='utf-8')
        assert catalog_body.startswith('window.FM_DATA.cityStream=')
        page.route('**/fm-data/city-stream-catalog.js*',lambda r:r.fulfill(content_type='application/javascript',body=catalog_body))

    page.set_default_timeout(480000)

    page.on('console', lambda m: errors.append(m.text[:500]) if m.type=='error' and 'favicon' not in m.text and '404' not in m.text else None)
    quality='&q=0' if '--entries' in sys.argv else ''
    requested_quality=next((v.split('=',1)[1] for v in sys.argv if v.startswith('--qa-quality=')),None)
    if requested_quality is not None:
        assert requested_quality in ('0','1','2')
        quality='&q='+requested_quality
    if '--baseline' in sys.argv: quality+='&squareblock=12&citystream=0';count=132
    if '--fronts' in sys.argv:
        quality='&q=2'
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
    if '--gate' in sys.argv:
        shots={'brana':shots['brana'],'prujezd':[1046,1052.08,1036,1050.5,1.65,1.65],
               'nad-vchodem':[1065,1062,1052,1054,12,1]}
    if '--cemetery' in sys.argv:
        shots = {k:shots[k] for k in ('hrbitov','vstup')}
        shots['oddily']=[2546,1996,2565,1964,10,1]
        shots['ulicni-brana']=[2548,2063,2548,2048,1.8,1.3]
        shots['od-parku']=[2545,1808,2546,1820,1.75,1.4]
        shots['oploceni']=[2549,2098,2547,1920,128,0]
        shots['predel']=[2542,1890,2547,1904,1.8,1.2]
    if '--entries' in sys.argv:
        shots = {side+'-'+version:pose for side,pose in [
            ('jih',[1123,1095,1116,1106,1.65,2.1]),
            ('sever',[1110,1054,1114,1043,1.65,2.1]),
            ('brana',[1059,1057,1046,1052,1.65,2.1])
        ] for version in ('pred','po')}
    if '--fronts' in sys.argv:
        standard=shots
        shots={'silesia':[1104,1094,1099,1104,2,2.4],
               'optika':[1106,1056,1100,1042,2,2.3],
               'vychod':[1164,1092,1181,1082,2,2.2],
               'kvetiny':[1149,1099,1146,1112,2,2.3],
               'penzion':[1140,1060,1140,1046,2,2.3]}
        if '--paving' in sys.argv:
            shots={'kasna':[1106,1053,1123,1075,1.8,.7],
                   'dlazba':[1140,1059,1141,1049,1.65,.3],
                   'radnicni':[1158,1101,1157,1112,1.75,.65],
                   'zamek':[1090,1094,1078,1088,1.65,.6]}
        if '--windows' in sys.argv:
            shots={'hotel-detail':[1100,1099,1098,1104,1.7,1.75],
                   'hotel-z-boku':[1103,1100,1098,1104,1.7,1.75],
                   'obchody':[1149,1106,1146,1112,1.7,1.7],**shots}
        if '--all' in sys.argv:
            shots.update({('vychod-detail' if k=='vychod' else k):v for k,v in standard.items()})
            shots['vykon']=shots.get('kasna') or shots['silesia']
    if '--day-check' in sys.argv and '--night' in sys.argv and '--windows' in sys.argv:
        shots.update({'den-hotel':shots['hotel-detail'],'den-obchody':shots['obchody']})
    if '--day-check' in sys.argv and '--night' in sys.argv and '--paving' in sys.argv:
        shots.update({'den-kasna':shots['kasna'],'den-dlazba':shots['dlazba'],'den-radnicni':shots['radnicni']})
    if '--nad-rybnikem' in sys.argv:
        shots.update({'nad-rybnikem-1441':[1293,147,1272.8903888567247,126.30780527398589,6,2.4],
                      'nad-rybnikem-2298':[1323,122,1303.3307923981422,102.6040452336352,6,3.8]})
        if '--nad-all-five' in sys.argv:
            shots.update({'nad-rybnikem-3019':[1434,66,1401.8477101569206,90.8637226781496,9,4.2],
                          'nad-rybnikem-3297':[1439,148,1438.7056246179243,130.9944907676523,4,2],
                          'nad-rybnikem-3851':[1276,77,1260.6957327441417,93.59022600084313,5,3.1]})

    if '--purkyne' in sys.argv:
        shots.update({'purkyne-2985':[1397,368,1368.3699090186076,364.3341889235462,8,7.5],
                      'purkyne-2986':[1403,352,1374.6031616383366,347.1526562815644,8,7.5],
                      'purkyne-2987':[1409,334,1380.2269962022008,329.6259097838237,8,7.5],
                      'purkyne-2988':[1415,316,1386.405983137972,312.2880012506877,8,7.5],
                      'purkyne-1796':[1408,280,1431.6091392410094,275.01410256016703,5,4.2]})
    if '--horni' in sys.argv:
        shots.update({'horni-2329':[1117,-14,1137.2002379251921,-14.792259247559286,5,4.0],
                      'horni-ev82':[1161,-76,1151.0366700694367,-58.69435775236997,4.8,3.8]})
    if '--horni-north' in sys.argv:
        shots.update({'horni-1765':[1208,-137,1235.3021421543376,-148.9105058354993,6.5,4.5],
                      'horni-1773':[1217,-188,1247.81488337818,-172.48563692674142,7,5],
                      'horni-1772':[1250,-233,1275.8375001564655,-219.2468857219076,4.5,3.8],
                      'horni-1771':[1299,-237,1302.6901629669017,-220.46115843144662,5.5,3.5]})
    if '--hrad' in sys.argv:
        shots.update({'hrad-1775':[1279,-276,1309.4891653875566,-263.2488000196246,6.7,4.7],
                      'hrad-vez':[1271,-237,1300.0466690518535,-247.06643618684407,8,13]})
    if '--horni-north2' in sys.argv:
        shots.update({'north2-3938':[1340,-331,1360.1411461724208,-322.8132316004264,5.2,3.0],
                      'north2-3620':[1344,-349,1363.944175333001,-341.39445564532025,5.7,3.7],
                      'north2-1777':[1353,-354,1374.2173713123887,-358.88881273003585,6.6,4.0],
                      'north2-3676':[1364,-375,1385.6164267855918,-380.92662628363666,5.7,3.8],
                      'north2-132':[1391,-411,1361.4885403226215,-418.85447846318493,5.8,3.8]})
    if '--zatisi' in sys.argv:
        shots.update({'zatisi-3590':[1403,-359,1396.2779747407787,-340.0503468654573,5.8,3.0],
                      'zatisi-3588':[1417,-351,1413.9882207176452,-330.60608304803725,5.7,3.5],
                      'zatisi-3752':[1403,-359,1421.6404642235368,-366.8270458227544,6.8,4.4],
                      'zatisi-3752-vychod':[1445,-338,1421.6404642235368,-366.8270458227544,7.2,4.4],
                      'zatisi-1778':[1437,-326,1455.5642553832479,-345.20772769701233,5.6,3.4],
                      'zatisi-3433':[1445,-343,1434.154008122251,-322.5812469013751,6.3,3.5]})
    if '--vresova' in sys.argv:
        shots.update({'vresova-3451':[1404.8,-423.2,1408.963544288088,-406.0512267757624,4.0,2.4],
                      'vresova-3452':[1440.1,-407.0,1440.7684336815796,-387.4458706443976,4.5,2.7],
                      'vresova-3452-vychod':[1459,-396,1440.7684336815796,-387.4458706443976,4.3,2.7],
                      'vresova-3547':[1366.95,-292.01,1381.8177388473591,-309.8974427369783,4.8,3.0],
                      'vresova-3555':[1389.23,-282.14,1404.2026599491892,-296.72908927642544,4.9,3.0]})
    if '--vresova-east' in sys.argv:
        shots.update({'east-3492':[1486.53531,-382.47709,1476.2544975972655,-372.1499355636648,5.0,3.8],
                      'east-3453':[1525.0,-371.0,1520.934314067888,-349.103375147533,5.0,3.0],
                      'east-3454':[1551.4198,-351.4567,1543.3040959650452,-338.7089056346553,4.6,2.4],
                      'east-3435':[1505.0851,-373.5236,1511.9037325229383,-389.1196362040863,5.1,3.6],
                      'east-3435-vychod':[1523.9451,-364.4254,1511.9037325229383,-389.1196362040863,5.6,3.7],
                      'east-3303':[1458.6998,-395.9129,1477.0945989056647,-408.17854932174606,5.1,3.3],
                      'east-3303-vychod':[1486.5353,-382.4771,1477.0945989056647,-408.17854932174606,5.3,3.4]})
    if '--dale' in sys.argv:
        shots.update({'dale-3608':[1578.663645,-338.766059,1576.214195214075,-322.74860214706484,4.6,2.4],
                      'dale-3574':[1555.777665,-287.491795,1561.3974582016463,-299.2053778259961,5.0,3.8],
                      'dale-3459':[1612.343265,-337.676064,1602.2146908625396,-350.79315314268484,6.1,4.6],
                      'dale-3459-zapad':[1578.663645,-338.766059,1602.2146908625396,-350.79315314268484,6.0,4.7],
                      'dale-3876':[1648.6,-309.4,1652.3439936523955,-326.84434889522424,4.7,2.9],
                      'dale-3830':[1389.226605,-282.141921,1382.0912434517948,-269.23604887906674,4.5,2.7]})
    if '--zatisi-next' in sys.argv:
        shots.update({'next-3446': [1603.1224949999798, -266.63729519981996, 1592.57321861647, -249.99496283810933, 5.6, 4.0], 'next-3915': [1603.1224949999798, -266.63729519981996, 1609.117019205622, -244.10584962854628, 4.6, 2.4], 'next-3520': [1554.4717499999786, -208.98989599947737, 1550.3888636778179, -193.48838582377257, 5.4, 3.3], 'next-3522': [1554.4717499999786, -208.98989599947737, 1563.102764783159, -220.53967559574434, 5.3, 3.4], 'next-3529': [1592.3216399998737, -194.2193487999417, 1615.1147911514727, -209.86543580820978, 5.7, 4.0], 'next-3822': [1592.3216399998737, -194.2193487999417, 1571.7914984107172, -181.0194010902082, 5.3, 3.8]})
    if '--zatisi-east2' in sys.argv:
        shots.update({'east2-3536': [1678.8872100000158, -233.95968399965827, 1665.5790010327596, -220.98691433124597, 4.7, 2.4], 'east2-3804': [1669.4788500000336, -237.94150319956282, 1649.4975135895656, -232.05943286061938, 5.1, 3.8], 'east2-3630': [1697.884305000037, -225.9515559993292, 1680.82932575701, -207.11032111114295, 4.9, 2.8], 'east2-1785': [1678.8872100000158, -233.95968399965827, 1674.2811328419627, -248.50356364120321, 5.4, 4.0], 'east2-3804-zapad': [1631.650604999879, -254.4471447996176, 1649.4975135895656, -232.05943286061938, 5.1, 3.8]})
    if '--zatisi-jv' in sys.argv:
        shots.update({'jv-3259': [1745.40951, -206.3872544, 1734.9357325948718, -193.02559273015908, 4.7, 3.8], 'jv-1784': [1763.367645, -267.7050456, 1750.7913444448825, -255.7399792081048, 5.1, 4.1], 'jv-1784-jih': [1745.40951, -232.45816, 1750.7913444448825, -255.7399792081048, 5.4, 4.1], 'jv-1783': [1782.155505, -260.3642616, 1807.692636750063, -266.5695597833524, 5.7, 4.5]})
    if '--lesu2' in sys.argv:
        shots.update({'lesu2-3495': [2104.6876499998602, -267.81626959937233, 2123.8897415712127, -252.66844678380576, 5.5, 4.0], 'lesu2-3427': [2125.0411649998405, -216.79782079983772, 2119.2173897064317, -196.41863826940096, 4.7, 3.0], 'lesu2-3304': [2143.612575000014, -208.07785919988333, 2154.9001790198085, -233.38435896571738, 5.3, 4.1], 'lesu2-3497': [2171.779935000055, -170.06149599976567, 2153.9658442743553, -178.56332360292475, 4.9, 3.6], 'lesu2-1819': [2184.694785000002, -289.4827047996743, 2199.5589525294627, -275.1139067207352, 4.3, 3.1], 'lesu2-3254': [2170.950209999843, -194.05251279957264, 2187.2321347981374, -220.6177268967137, 5.0, 3.4], 'lesu2-1818': [2199.4927499999108, -181.78450560004103, 2192.514700207492, -171.02594882162074, 4.2, 3.0], 'lesu2-2521': [2104.6876499998602, -267.81626959937233, 2095.7744476689904, -283.3423907852759, 4.6, 3.5]})
    if '--lesu3' in sys.argv:
        shots.update({'lesu3-3717': [2059.2980850000326, -382.19903119967313, 2058.1479615980115, -358.34427632663125, 5.6, 4.4], 'lesu3-3738': [2100.885345000027, -354.50425519925955, 2089.5803822542566, -337.95363232751396, 4.8, 4.1], 'lesu3-3212': [2125.127744999827, -302.6293815999906, 2101.65742114015, -304.45499753309986, 4.8, 3.8], 'lesu3-3437': [2129.8752149999395, -345.6953143998459, 2120.7784001086256, -330.88744716956217, 5.3, 4.2], 'lesu3-1822': [2169.543285000063, -374.680288799531, 2148.093767633144, -376.10192446493903, 4.3, 3.2], 'lesu3-7': [2157.5952449998795, -304.0975383997611, 2155.4944494575366, -325.00102610143045, 5.3, 4.6], 'lesu3-3873': [2152.4004449999225, -347.84193759964216, 2168.231188966395, -351.16857921773897, 4.1, 3.0], 'lesu3-1821': [2184.694785000002, -289.4827047996743, 2185.766986418133, -325.2715293469333, 5.3, 3.7]})
    batch684_targets={'batch684-2116': 'OB.91730653', 'batch684-2743': 'OB.91730116', 'batch684-2688': 'OB.91730307', 'batch684-2718': 'OB.91730772', 'batch684-2787': 'OB.91730418', 'batch684-nike': 'OB.1137051327', 'batch684-3488': 'OB.91730607', 'batch684-3029': 'OB.91730241', 'batch684-2853': 'OB.91730347', 'batch684-2724': 'OB.91730789', 'batch684-2859': 'OB.91730657', 'batch684-2808': 'OB.91730376', 'batch684-2879': 'OB.91730371', 'batch684-2742': 'OB.91730152', 'batch684-1873': 'OB.91730629', 'batch684-garage': 'OB.91730786'}
    if '--batch684' in sys.argv:
        shots.update({'batch684-2116': [2301.2723441478806, 713.8534454740382, 2307.1100362575344, 701.1396118475102, 4.8, 3.2], 'batch684-2743': [2360.2179367295803, 740.8997585188617, 2354.8444922032636, 752.6134647457428, 4.8, 3.2], 'batch684-2688': [2294.3716311836224, 759.493468665281, 2288.102618296626, 772.2440033506971, 4.8, 3.2], 'batch684-2718': [2365.0563076453595, 794.4272404351362, 2353.445199128712, 787.1492669281603, 4.8, 3.2], 'batch684-2787': [2373.325265560884, 781.2351385973485, 2385.331637409932, 788.7608676099561, 4.8, 3.2], 'batch684-nike': [2403.61, 721.89, 2398.1186387771286, 681.9895525069558, 6.0, 3.2], 'batch684-3488': [2305.9298488521795, 596.7867161264276, 2301.2230788669544, 608.33124585014, 4.8, 3.2], 'batch684-3029': [2228.7602042540298, 565.6890881426488, 2221.6790326629507, 583.7120413744631, 4.8, 3.2], 'batch684-2853': [2173.9981111039747, 554.269697418673, 2183.6594995405644, 566.2997870711106, 4.8, 3.2], 'batch684-2724': [2345.154255786541, 826.1785079569534, 2357.6270644932747, 833.9966048419351, 4.8, 3.2], 'batch684-2859': [2346.2681376742, 884.6915044913297, 2355.968306388018, 873.1407236144662, 4.8, 3.2], 'batch684-2808': [2419.1030914946086, 944.5986989356238, 2409.670380298157, 956.7622789679715, 4.8, 3.2], 'batch684-2879': [2433.9945294504355, 956.1468314067909, 2421.5240999442076, 972.2275810637726, 4.8, 3.2], 'batch684-2742': [2391.159764647361, 922.3908046615622, 2383.1436474215157, 931.9362482812274, 4.8, 3.2], 'batch684-1873': [2429.8261368889503, 952.9142927067238, 2439.4922076134426, 940.4497931151409, 4.8, 3.2], 'batch684-garage': [2437.0401356378966, 958.5086626693017, 2429.517452004681, 968.2092421236019, 4.8, 2.4]})
        group=next((v.split('=',1)[1] for v in sys.argv if v.startswith('--batch684-group=')), 'all')
        keys=list(batch684_targets)
        groups={'a':keys[:8],'b':keys[8:], 'b-south':keys[9:], 'all':keys}
        if '--batch684-perf' in sys.argv: shots['vykon']=shots['centrum']
        shots={k:shots[k] for k in groups[group]+(['vykon'] if '--batch684-perf' in sys.argv else [])}
    if '--batch633' in sys.argv:
        shots.update({'batch633-3437': [2129.8752149999395, -345.6953143998459, 2120.7784001086256, -330.88744716956217, 5.3, 4.2], 'batch633-3717': [2059.2980850000326, -382.19903119967313, 2058.1479615980115, -358.34427632663125, 5.6, 4.4], 'batch633-3494': [2059.4712450000056, -464.8050959992763, 2047.2319574043356, -442.3370415514367, 5.3, 4.2], 'batch633-3909': [1792.1915699999095, -505.4018559995176, 1789.5177236481613, -488.46795196845, 4.7, 3.8], 'batch633-3464': [1730.2435799998502, -497.1824023998801, 1710.0714138000797, -500.57549058022795, 4.8, 3.6], 'batch633-2481': [1625.6477249999625, -354.7267031994882, 1615.675484886581, -367.6026606689407, 5.2, 4.2], 'batch633-3458': [1542.2639699998358, -355.73884159946175, 1553.63562343983, -374.96504035845294, 4.8, 3.3], 'batch633-2910': [1504.0028250000053, -210.34682879952874, 1487.8683213294764, -214.3060919750532, 5.2, 4.1], 'batch633-2368': [1489.262580000002, -183.4528655997803, 1501.7665513447998, -178.8671768725666, 5.1, 4.2], 'batch633-2686': [1543.8368400000172, -134.4698159995325, 1550.436784601369, -145.41769906604276, 4.9, 3.8], 'batch633-2872': [1553.021534999949, -130.61034319947711, 1542.1824021174125, -117.60239133345112, 4.8, 3.7], 'batch633-1766': [1462.942260000014, -126.71750319982203, 1447.6780103343517, -132.57057176940407, 5.0, 4.1], 'batch633-2915': [1365.9149399998835, -208.6339791992696, 1360.622910558065, -195.96209227798778, 5.3, 4.0], 'batch633-2908': [1394.8254449998935, -197.0555607998936, 1382.2097484743435, -218.12634666036186, 5.1, 3.9], 'batch633-2113': [2202.2416649999936, 673.6392784000952, 2207.0485331757, 660.9396458344307, 4.9, 4.2], 'batch633-2115': [2261.339730000071, 695.5059168003659, 2261.477694924152, 682.0170048044599, 4.9, 4.4], 'batch633-2355': [2290.5749100000307, 708.0074944002562, 2289.672925044904, 692.7195973307847, 4.9, 4.4]})
    if '--lesu' in sys.argv:
        shots.update({'lesu-1807': [1995.3443249998597, -97.73252879934667, 2011.4153546742482, -83.9850839080229, 4.7, 3.8], 'lesu-2147': [2100.0556200000715, -259.21865439926705, 2087.043940571892, -269.17731981326006, 5.2, 5.0], 'lesu-2385': [2095.0484099999994, -249.88696079927655, 2079.1408099834043, -255.22864780988056, 5.1, 4.2], 'lesu-3857': [2086.8160949999187, -231.35704239927472, 2070.316948017036, -239.54657473822667, 4.5, 3.5], 'lesu-1823': [2067.1335749998334, -198.8128999998824, 2052.960128597697, -211.16717287524602, 4.6, 4.0], 'lesu-3429': [2049.3702449998755, -175.81177679978904, 2071.315043176018, -160.62001798389602, 4.5, 3.4], 'lesu-1814': [2035.5679500000672, -159.29501279960425, 2055.177993880257, -143.17167106971365, 4.6, 3.5]})
    if '--zatisi-east3' in sys.argv:
        shots.update({'east3-3715': [1904.8393649998206, -295.09951679971846, 1919.836161612647, -290.1507892979845, 3.8, 2.4], 'east3-3428': [1914.4786049999375, -318.74573919944766, 1930.7201828058899, -314.51535309304796, 5.1, 3.7], 'east3-3646': [1924.6228950000611, -348.1311199998604, 1942.0073910273745, -339.9186456284625, 5.1, 3.7], 'east3-3194': [1927.8840749999786, -357.9521992000379, 1905.2373350313967, -364.1800488714726, 5.3, 4], 'east3-1781': [1942.0254749999046, -397.64804480002476, 1917.2735795559488, -402.15779099950095, 5.3, 4]})
    if '--zatisi-northjv' in sys.argv:
        shots.update({'northjv-3908': [1655.142645, -384.4902456, 1666.87969675491, -367.60851116602225, 4.0, 2.4], 'northjv-3447': [1668.93051, -308.3574176, 1673.134719360054, -321.6127491253744, 5.1, 3.8], 'northjv-1780': [1750.524945, -399.127324, 1763.5287343050134, -405.7686758759813, 6.0, 4.7], 'northjv-3911': [1889.33433, -266.881988, 1869.8336424299437, -273.5698759970732, 4.6, 3.2], 'northjv-1782': [1899.40647, -285.3340496, 1875.9179942099365, -295.43590266549086, 5.0, 3.9]})
    if '--stream' in sys.argv and 'centrum' in shots: shots['vykon']=shots['centrum']
    if '--nad-only' in sys.argv:
        assert '--nad-rybnikem' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('nad-rybnikem-') or k=='vykon'}
    if '--purkyne-only' in sys.argv:
        assert '--purkyne' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('purkyne-') or k=='vykon'}
    if '--north-all' in sys.argv:
        assert '--purkyne' in sys.argv and '--nad-all-five' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith(('purkyne-','nad-rybnikem-')) or k=='vykon'}
    if '--horni-only' in sys.argv:
        assert '--horni' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('horni-') or k=='vykon'}
    if '--horni-and-nad' in sys.argv:
        assert '--horni' in sys.argv and '--nad-all-five' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith(('horni-','nad-rybnikem-','north2-')) or k=='vykon' or ('--hrad-affected' in sys.argv and k.startswith('hrad-'))}
    if '--horni-north-only' in sys.argv:
        assert '--horni-north' in sys.argv
        shots={k:v for k,v in shots.items() if k in ('horni-1765','horni-1773','horni-1772','horni-1771','vykon')}
    if '--horni-north-affected' in sys.argv:
        assert '--horni-north' in sys.argv and '--horni-and-nad' in sys.argv
        shots={k:v for k,v in shots.items() if k!='nad-rybnikem-3297'}
    if '--horni-1771-only' in sys.argv:
        assert '--horni-north' in sys.argv
        shots={k:v for k,v in shots.items() if k=='horni-1771'}
    if '--hrad-only' in sys.argv:
        assert '--hrad' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('hrad-')}
    if '--hrad-affected' in sys.argv:
        assert '--hrad' in sys.argv and '--horni-north' in sys.argv and '--horni-and-nad' in sys.argv
        shots={k:v for k,v in shots.items() if k not in ('nad-rybnikem-1441','nad-rybnikem-2298','nad-rybnikem-3297')}
    if '--horni-north2-only' in sys.argv:
        assert '--horni-north2' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('north2-')}
    if '--horni-north2-release' in sys.argv:
        assert '--horni-north2' in sys.argv and '--hrad' in sys.argv and '--horni-north' in sys.argv
        selection=('north2-3938','north2-3620','north2-1777','north2-3676','north2-132','hrad-1775','hrad-vez','horni-1771','vykon')
        shots={k:shots[k] for k in selection}
    if '--zatisi-only' in sys.argv:
        assert '--zatisi' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('zatisi-')}
    if '--zatisi-release' in sys.argv:
        assert '--zatisi' in sys.argv and '--horni-north2' in sys.argv and '--hrad' in sys.argv
        selection=('zatisi-3590','zatisi-3588','zatisi-3752','zatisi-3752-vychod','zatisi-1778','zatisi-3433','north2-3938','north2-3676','north2-132','hrad-vez','vykon')
        shots={k:shots[k] for k in selection}
    if '--vresova-only' in sys.argv:
        assert '--vresova' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('vresova-')}
    if '--vresova-release' in sys.argv:
        assert '--vresova' in sys.argv and '--zatisi' in sys.argv and '--horni-north2' in sys.argv and '--hrad' in sys.argv
        selection=('vresova-3451','vresova-3452','vresova-3452-vychod','vresova-3547','vresova-3555','zatisi-3590','zatisi-3752','zatisi-1778','zatisi-3433','north2-132','hrad-vez','vykon')
        shots={k:shots[k] for k in selection}
    if '--east-only' in sys.argv:
        assert '--vresova-east' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('east-')}
    if '--east-release' in sys.argv:
        assert '--vresova-east' in sys.argv and '--vresova' in sys.argv and '--zatisi' in sys.argv
        selection=('east-3492','east-3453','east-3454','east-3435','east-3435-vychod','east-3303','east-3303-vychod','vresova-3451','vresova-3452','zatisi-3752','zatisi-3433','vykon')
        shots={k:shots[k] for k in selection}
    if '--dale-only' in sys.argv:
        assert '--dale' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('dale-')}
    if '--dale-release' in sys.argv:
        assert '--dale' in sys.argv and '--vresova-east' in sys.argv and '--vresova' in sys.argv
        selection=('dale-3608','dale-3574','dale-3459','dale-3459-zapad','dale-3876','dale-3830','east-3454','east-3303-vychod','vresova-3555','vykon')
        shots={k:shots[k] for k in selection}
    if '--zatisi-next-only' in sys.argv:
        assert '--zatisi-next' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('next-')}
    if '--zatisi-next-release' in sys.argv:
        assert '--zatisi-next' in sys.argv and '--dale' in sys.argv
        selection=('next-3446', 'next-3915', 'next-3520', 'next-3522', 'next-3529', 'next-3822', 'dale-3574', 'dale-3830', 'vykon')
        shots={k:shots[k] for k in selection}
    if '--zatisi-east2-only' in sys.argv:
        assert '--zatisi-east2' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('east2-')}
    if '--zatisi-east2-release' in sys.argv:
        assert '--zatisi-east2' in sys.argv and '--zatisi-next' in sys.argv
        selection=('east2-3536', 'east2-3804', 'east2-3630', 'east2-1785', 'east2-3804-zapad', 'next-3915', 'next-3522', 'vykon')
        shots={k:shots[k] for k in selection}
    if '--zatisi-jv-only' in sys.argv:
        assert '--zatisi-jv' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('jv-')}
    if '--zatisi-jv-release' in sys.argv:
        assert '--zatisi-jv' in sys.argv and '--zatisi-east2' in sys.argv
        selection=('jv-3259','jv-1784','jv-1784-jih','jv-1783','east2-3536','east2-1785','vykon')
        shots={k:shots[k] for k in selection}
    if '--lesu2-only' in sys.argv:
        shots={k:v for k,v in shots.items() if k.startswith('lesu2-')}
    if '--lesu2-release' in sys.argv:
        selection=('lesu2-3495', 'lesu2-3427', 'lesu2-3304', 'lesu2-3497', 'lesu2-1819', 'lesu2-3254', 'lesu2-1818', 'lesu2-2521', 'lesu-2147', 'lesu-2385', 'vykon')
        shots={k:shots[k] for k in selection}
    if '--lesu3-only' in sys.argv:
        shots={k:v for k,v in shots.items() if k.startswith('lesu3-')}
    if '--lesu3-release' in sys.argv:
        selection=('lesu3-3717', 'lesu3-3738', 'lesu3-3212', 'lesu3-3437', 'lesu3-1822', 'lesu3-7', 'lesu3-3873', 'lesu3-1821', 'lesu2-3495', 'lesu2-2521', 'vykon')
        shots={k:shots[k] for k in selection}
    if '--batch633-north' in sys.argv:
        selection=('batch633-3437','batch633-3494','batch633-3909','batch633-3464','batch633-2481','batch633-3458','batch633-2910','batch633-2686','batch633-2872','batch633-2915','lesu2-3495','vykon')
        shots={k:shots[k] for k in selection}
    if '--batch633-east-ref' in sys.argv:
        shots={k:shots[k] for k in ('batch633-2113','batch633-2115','batch633-2355')}
    if '--batch633-east-test' in sys.argv:
        shots={k:shots[k] for k in ('batch633-2113','batch633-2115','batch633-2355','vykon')}
    if '--batch633-only' in sys.argv:
        shots={k:v for k,v in shots.items() if k.startswith('batch633-')}
    if '--batch633-release' in sys.argv:
        selection=('batch633-3437', 'batch633-3717', 'batch633-3494', 'batch633-3909', 'batch633-3464', 'batch633-2481', 'batch633-3458', 'batch633-2910', 'batch633-2368', 'batch633-2686', 'batch633-2872', 'batch633-1766', 'batch633-2915', 'batch633-2908', 'batch633-2113', 'batch633-2115', 'batch633-2355', 'lesu2-3495', 'vykon')
        shots={k:shots[k] for k in selection}
    if '--lesu-only' in sys.argv:
        assert '--lesu' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('lesu-')}
    if '--lesu-release' in sys.argv:
        assert '--lesu' in sys.argv and '--zatisi-east3' in sys.argv
        selection=('lesu-1807','lesu-2147','lesu-2385','lesu-3857','lesu-1823','lesu-3429','lesu-1814','east3-3715','east3-3428','vykon')
        shots={k:shots[k] for k in selection}
    if '--zatisi-east3-only' in sys.argv:
        assert '--zatisi-east3' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('east3-')}
    if '--zatisi-east3-release' in sys.argv:
        assert '--zatisi-east3' in sys.argv and '--zatisi-northjv' in sys.argv
        selection=('east3-3715','east3-3428','east3-3646','east3-3194','east3-1781','northjv-3911','northjv-1782','vykon')
        shots={k:shots[k] for k in selection}
    if '--zatisi-northjv-only' in sys.argv:
        assert '--zatisi-northjv' in sys.argv
        shots={k:v for k,v in shots.items() if k.startswith('northjv-')}
    if '--zatisi-northjv-release' in sys.argv:
        assert '--zatisi-northjv' in sys.argv and '--zatisi-jv' in sys.argv
        selection=('northjv-3908','northjv-3447','northjv-1780','northjv-3911','northjv-1782','jv-3259','jv-1784','vykon')
        shots={k:shots[k] for k in selection}
    if '--drive-only' in sys.argv:
        assert '--drive' in sys.argv
        shots={'vykon':shots['centrum']}
    if '--hospital' in sys.argv:
        shots={'areal':[1695,643,1596,476,126,5],
               'urgent':[1657,517,1651,502,2,3.8],
               'park':[1571,552,1577,502,2,7],
               'heliport':[1674,531,1640,479,43,16]}
    dot_views={
        'dot-kostikovo':('BU.29274723',[1821,1672,1808,1691,4,6]),
        'dot-masaryka':('BU.29275606',[1774,1684,1752,1676,3.8,5]),
        'dot-podebrad':('OB.91730314',[2200,1629,2218,1644,3.4,4]),
        'dot-capka':('OB.91708553',[2456,1872,2437,1888,7,3]),
        'dot-alse':('OB.115220629',[2662,1251,2675,1236,3.2,3]),
        'dot-vysluni':('OB.115220278',[2686,1115,2701,1103,3.2,3]),
        'dot-ctvrt':('OB.115220701',[2870,1194,2856,1181,14,2])
    }
    if '--dot886' in sys.argv:
        dot_views={
            'cihelni2913':('BU.29276119',[1960,1236,1951,1221,2.4,4]),
            'tesinska1095':('BU.29274801',[1592,1578,1570,1597,3,5]),
            'jiraskova490':('BU.29274620',[1667,1253,1677,1260,2.3,5]),
            'jiraskova491':('BU.29274621',[1650,1265,1665,1270,2.3,5]),
            'jiraskova488':('BU.29274618',[1691,1235,1703,1245,2.3,5]),
            'zizkova489':('BU.29274619',[1725,1265,1710,1264,2.3,5]),
        }
        shots.update({name:pose for name,(_,pose) in dot_views.items()})
    if '--dot880' in sys.argv:
        dot_views={
            'lysohorsky':('OB.91730779',[2350,1494,2356,1510,3.8,4]),
            'sokolovna':('BU.29274729',[1950,1576,1984,1591,7,5]),
            'nov3063':('OB.91730406',[2274,1743,2285,1704,10,12]),
            'nov3071':('OB.91708517',[2377,1760,2395,1803,10,12]),
            'nov3072':('OB.91730420',[2312,1727,2350,1715,11,12]),
            'nov3075':('OB.91730113',[2404,1775,2395,1743,10,12]),
            'nov3076':('OB.91730727',[2406,1726,2446,1734,11,12]),
            'nov3076-front':('OB.91730727',[2487,1750,2446,1734,11,12])
        }
        shots={name:pose for name,(_,pose) in dot_views.items()}
    if '--dot' in sys.argv or '--dot-only' in sys.argv:
        selected={name:pose for name,(_,pose) in dot_views.items()}
        shots=selected if '--dot-only' in sys.argv else {**selected,**shots}
    hours={}
    if '--light-cycle' in sys.argv:
        for period,clock in [('soumrak','17:15'),('noc','21:16')]:
            for view in ('centrum','ulice'):
                name=period+'-'+view
                shots[name]=shots[view]
                hours[name]='2026-12-21T'+clock+':00Z'
    detailedQA={}; cycled={}
    gcQA={}
    if '--qa-gc-before-shots' in sys.argv:
        gcQA['startup']=page.evaluate('()=>{const before=performance.memory?.usedJSHeapSize;window.gc();return {before,after:performance.memory?.usedJSHeapSize}}')
        print('diagnostic GC startup',gcQA['startup'],flush=True)
    planById={p['id']:p for p in json.loads((root/'tools/staged-map-plan.json').read_text())['models']}
    streamById={r['id']:r for r in json.loads((root/'tools/city-stream-registry.json').read_text())['models'].values()}
    if '--drift' in sys.argv:
        drift=page.evaluate('squareRoute.driftCheck()')
        (out/'drift.json').write_text(json.dumps(drift,indent=2))
        shots={'camaro':[1194,1677,1196.3,1670.4,1.3,.82],
               'slalom':[1190.4,1676,1215,1655,2.1,1.35]}
    if '--fps' in sys.argv:
        shots['slalom']=[1190.4,1676,1215,1655,2.1,1.35]
    if '--grade' in sys.argv or '--grade-only' in sys.argv:
        raw=page.evaluate('JSON.stringify(squareRoute.grade())')
        (out/'grade.json').write_text(raw)
        survey=json.loads(raw)
        probes=json.loads((HERE/'grade-probes.json').read_text())
        assert len(survey)==count
        bottoms=[v for m in survey.values() for v in m['bottom']]
        assert len(bottoms)==763 and max(bottoms)<-.249
        # Probe indices refer to the displayed mesh, including the four custom
        # Zámecká houses. Heights are millimetres above the final terrain.
        report={}
        for key,(address,index,previous) in probes.items():
            vertices=survey[key]['a']
            height=dict(zip(vertices[::2],vertices[1::2]))[index]
            report[address]=[previous,height]
            assert height>=50 and height<=max(previous+5,90),(address,previous,height)
        (out/'clearance.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
        if '--grade-only' in sys.argv:
            shots={}
        shots.update(json.loads((HERE/'gradeviews.json').read_text()))
    for name, pose in shots.items():
        if name in hours:
            page.evaluate('t=>{window.qaTime=t}',hours[name])
        if '--stream' in sys.argv and name=='vykon': page.evaluate('squareRoute.setQuality(0)')
        if name in ('den-hotel','den-kasna'):
            page.evaluate('()=>{window.qaDay=true;squareRoute.setQuality(2)}')
        if '--all' in sys.argv and '--fronts' in sys.argv and name in ('hrbitov','vykon'):
            page.evaluate('q=>squareRoute.setQuality(q)', 0 if name=='vykon' else 1)
        if '--entries' in sys.argv:
            page.evaluate("before=>squareRoute.entries(before)", name.endswith('-pred'))
        if '--qa-gc-before-shots' in sys.argv:
            gcQA[name]=page.evaluate('()=>{const before=performance.memory?.usedJSHeapSize;window.gc();return {before,after:performance.memory?.usedJSHeapSize}}')
            (out/'gc-qa.json').write_text(json.dumps(gcQA,indent=2))
        page.evaluate('pose => {squareRoute.pose=pose}', pose)
        page.wait_for_function('x=>squareRoute.snapshot().position[0]===x', arg=pose[0])
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
        if '--stream' in sys.argv or name in dot_views:
            if name in dot_views and not reference:
                page.wait_for_function('id=>squareRoute.stream().active.includes(id)',arg=dot_views[name][0],timeout=60000)
            page.wait_for_timeout(600)
            page.wait_for_function('squareRoute.stream().loading===0')
        data[name]=page.evaluate('({...squareRoute.snapshot(),...FM_RENDER_STATUS(),stream:squareRoute.stream()})')
        if '--fps' in sys.argv and name in ('centrum','ulice','mistek','slalom'):
            page.wait_for_function('squareRoute.stream().loading===0')
            result=page.evaluate('FM_SQUARE_BENCH(8)')
            print(name,result,flush=True)
            data[name]['bench']=result
            (out/'fps.json').write_text(json.dumps(data,indent=2))
        if name in dot_views:
            assert (dot_views[name][0] in data[name]['stream']['active']) == (not reference),(name,data[name]['stream'])
        if name=='lysohorsky' and not reference:
            delta=page.evaluate("squareRoute.targetQA('OB.91730425').y-squareRoute.targetQA('OB.91730779').y")
            assert abs(delta-.043243408203125)<.00001,delta
        if '--draws' in sys.argv:
            data[name]['draws']=page.evaluate('squareRoute.draws()')
        if name.startswith('nad-rybnikem-'):
            target={'nad-rybnikem-1441':'BU.29275012','nad-rybnikem-2298':'BU.29275582','nad-rybnikem-3019':'BU.29276205','nad-rybnikem-3297':'BU.29931551','nad-rybnikem-3851':'BU.31385142'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('purkyne-'):
            target={'purkyne-2985':'BU.29276179','purkyne-2986':'BU.29276180','purkyne-2987':'BU.29276181','purkyne-2988':'BU.29276182','purkyne-1796':'BU.29275164'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']


        if name.startswith('horni-'):
            target={'horni-2329':'OB.157535952','horni-ev82':'OB.157536012','horni-1765':'OB.157536028','horni-1773':'OB.157536048','horni-1772':'OB.157535934','horni-1771':'OB.157536056'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('hrad-'):
            target={'hrad-1775':'OB.157535922','hrad-vez':'OB.157535993'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('north2-'):
            target={'north2-3938':'OB.1367617733','north2-3620':'OB.296951739','north2-1777':'OB.157535915','north2-3676':'OB.157536040','north2-132':'OB.136625392'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('zatisi-'):
            target={'zatisi-3590':'OB.157535866','zatisi-3588':'OB.157535875','zatisi-3752':'OB.421331849','zatisi-3752-vychod':'OB.421331849','zatisi-1778':'OB.157536011','zatisi-3433':'OB.157536047'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('vresova-'):
            target={'vresova-3451':'OB.157535982','vresova-3452':'OB.157535862','vresova-3452-vychod':'OB.157535862','vresova-3547':'OB.157535861','vresova-3555':'OB.157535888'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('east-'):
            target={'east-3492':'OB.157536074','east-3453':'OB.157536037','east-3454':'OB.157536058','east-3435':'OB.157536033','east-3435-vychod':'OB.157536033','east-3303':'OB.157535900','east-3303-vychod':'OB.157535900'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('dale-'):
            target={'dale-3608':'OB.296951730','dale-3574':'OB.157535874','dale-3459':'OB.157536041','dale-3459-zapad':'OB.157536041','dale-3876':'OB.157536038','dale-3830':'OB.157535972'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('next-'):
            target={'next-3446': 'OB.157536051', 'next-3915': 'OB.1233641910', 'next-3520': 'OB.157536067', 'next-3522': 'OB.157535871', 'next-3529': 'OB.157535859', 'next-3822': 'OB.938094974'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('east2-'):
            target={'east2-3536': 'OB.157535880', 'east2-3804': 'OB.671968764', 'east2-3630': 'OB.157536039', 'east2-1785': 'OB.421331924', 'east2-3804-zapad': 'OB.671968764'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('jv-'):
            target={'jv-3259': 'OB.157535885', 'jv-1784': 'OB.157535899', 'jv-1784-jih': 'OB.157535899', 'jv-1783': 'OB.157535907'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('lesu2-'):
            target={'lesu2-3495': 'OB.157535889', 'lesu2-3427': 'OB.157536072', 'lesu2-3304': 'OB.157535872', 'lesu2-3497': 'OB.157535892', 'lesu2-1819': 'OB.157536000', 'lesu2-3254': 'OB.157535992', 'lesu2-1818': 'OB.157536003', 'lesu2-2521': 'OB.157536009'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('lesu3-'):
            target={'lesu3-3717': 'OB.211738239', 'lesu3-3738': 'OB.347819778', 'lesu3-3212': 'OB.157535926', 'lesu3-3437': 'OB.157535877', 'lesu3-1822': 'OB.157536019', 'lesu3-7': 'OB.157536063', 'lesu3-3873': 'OB.1180263465', 'lesu3-1821': 'OB.157535949'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('batch684-'):
            target=batch684_targets[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('batch633-'):
            target={'batch633-3437': 'OB.157535877', 'batch633-3717': 'OB.211738239', 'batch633-3494': 'OB.157535881', 'batch633-3909': 'OB.1233641890', 'batch633-3464': 'OB.157536018', 'batch633-2481': 'OB.157535958', 'batch633-3458': 'OB.157536049', 'batch633-2910': 'OB.157535883', 'batch633-2368': 'OB.157535932', 'batch633-2686': 'OB.157535950', 'batch633-2872': 'OB.157535963', 'batch633-1766': 'OB.157535956', 'batch633-2915': 'OB.157536071', 'batch633-2908': 'OB.157535970', 'batch633-2113': 'OB.91729878', 'batch633-2115': 'OB.91730102', 'batch633-2355': 'OB.91730310'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('lesu-'):
            target={'lesu-1807':'OB.92377811','lesu-2147':'OB.157535928','lesu-2385':'OB.157536010','lesu-3857':'OB.938094972','lesu-1823':'OB.157535961','lesu-3429':'OB.92377792','lesu-1814':'OB.92377827'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('east3-'):
            target={'east3-3715':'OB.296951727','east3-3428':'OB.157535965','east3-3646':'OB.157536057','east3-3194':'OB.157536007','east3-1781':'OB.157535917'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        if name.startswith('northjv-'):
            target={'northjv-3908': 'OB.1180263463', 'northjv-3447': 'OB.157535865', 'northjv-1780': 'OB.157536001', 'northjv-3911': 'OB.157535923', 'northjv-1782': 'OB.157535957'}[name]
            assert (target in data[name]['stream']['active']) == (not reference),data[name]['stream']
        dot_target='--dot886' in sys.argv and name in dot_views
        if dot_target:
            target=dot_views[name][0]
        if '--target-qa' in sys.argv and (dot_target or name.startswith(('purkyne-','nad-rybnikem-','horni-','hrad-','north2-','zatisi-','vresova-','east-','dale-','next-','east2-','jv-','northjv-','east3-','lesu-','lesu2-','lesu3-','batch633-','batch684-'))) and not reference:
            v=page.evaluate('id=>squareRoute.targetQA(id)',target);r=streamById[target];p=planById[target]
            assert v['gl'] and not v['glError'] and v['nearOk'] and v['farOk'] and v['activeBefore'] and v['parent'] and v['visible'] and v['groupsValid'] and v['colorFinite'] and v['uvFinite'],v
            assert v['fallbackCount'] and v['fallbackHidden'],v
            assert abs(v['x']-p['x'])<1e-5 and abs(v['z']-p['z'])<1e-5,v
            assert v['triangles']==r['nearTriangles'] and v['lodTriangles']==r['farTriangles'],v
            assert len(v['textures'])>=r['images'] and all(t['w']>0 and t['h']>0 and t['loaded'] and t['space']=='srgb' for t in v['textures']),v
            detailedQA[target]=v
            (out/'target-qa.json').write_text(json.dumps(detailedQA,indent=2))
            if '--cycle-target-cells' in sys.argv and r['cell'] not in cycled:
                q=page.evaluate('id=>squareRoute.cycleCell(id)',target)
                assert q['ok'] and all(z['count']>0 and not z['active'] and z['visible'] for z in q['restored']) and all(z['active'] and z['hidden'] for z in q['reload']),q
                cycled[r['cell']]=q
                (out/'cycle-qa.json').write_text(json.dumps(cycled,indent=2))

        if '--target-qa' in sys.argv and name=='vykon' and detailedQA:
            restored=page.evaluate('ids=>squareRoute.fallbackQA(ids)',list(detailedQA))
            # Far camera invokes ordinary outer distance culling, so restored fallback meshes may correctly remain invisible.
            # The explicit cell cycle above proves visibility restoration at the unloading transition before outer culling.
            assert all(v['count']>0 and not v['active'] for v in restored),restored
            (out/'fallback-qa.json').write_text(json.dumps(restored,indent=2))
        try:
            page.screenshot(path=out / (name+'.png'),timeout=30000)
        except Exception as error:
            data[name]['screenshotError']=str(error)
            # Do not silently pass a missing view. A smaller diagnostic view
            # is better than losing all numerical results to one GPU capture.
            try:
                page.set_viewport_size({'width':720,'height':404})
                page.screenshot(path=out/(name+'-diagnostic.png'),timeout=30000)
            except Exception as retry:
                data[name]['screenshotRetryError']=str(retry)
            finally:page.set_viewport_size(qa_viewport)
        (out/'city.json').write_text(json.dumps(dict(views=data,errors=errors),indent=2))
        print(name,data[name]['triangles'],data[name]['calls'], flush=True)
    if '--fronts' in sys.argv:
        fronts=page.evaluate('squareRoute.fronts()')
        (out/'fronts.json').write_text(json.dumps(fronts,indent=2))
        print(page.locator('#squareVersion').text_content(),flush=True)
        assert fronts and all(abs(m['matrixY']-m['y'])<.001 for m in fronts)
        assert not page.evaluate('squareRoute.scan().blocked')
    eagerQA=None
    if '--stream' in sys.argv:
        r=json.loads((root/'tools/square-import-registry.json').read_text())['models']
        ids=[v['id'] for v in r.values() if v['block']>=13]
        eagerQA=page.evaluate('ids=>squareRoute.eagerQA(ids)',ids)
        (out/'eager-qa.json').write_text(json.dumps(eagerQA,indent=2))
        assert len(eagerQA)==20 and all(m['near'] and m['far'] and m['parent'] and m['visible'] and m['finite'] and m['groups'] and not m['glError'] for m in eagerQA),eagerQA
    if '--hospital' in sys.argv:
        arrivals=[page.evaluate('car=>squareRoute.trauma(car)',car) for car in [False,True]]
        (out/'trauma.json').write_text(json.dumps(arrivals,indent=2))
        assert all(r['hp']==100 and r['money']==340 and r['free'] and not r['driving'] and not r['dead'] and r['wing']=='H' and set(r['doors'])==set('ABCDEFGHIJLOPRSTVZ') for r in arrivals),arrivals
    if '--gate' in sys.argv:
        gate=page.evaluate('squareRoute.gate()')
        (out/'gate.json').write_text(json.dumps(gate,indent=2))
        assert not gate['blocked'] and not gate['oldOpening'], gate
    if '--matrices' in sys.argv:
        matrices=page.evaluate('squareRoute.matrices()')
        (out/'matrices.json').write_text(json.dumps(matrices,indent=2))
        assert not matrices['mismatch'] and matrices['saved']>0, matrices
    if '--turn' in sys.argv:
        page.evaluate('squareRoute.setQuality(0)')
        turns=[]
        for x,z in [(1080,1054),(1165,980),(1250,1062.5),(1165,1140),(1080,1054)]:
            page.evaluate('pose=>{squareRoute.pose=pose}',[1165,1062.5,x,z,2.1,4])
            page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
            shot=page.evaluate('({...squareRoute.snapshot(),...FM_RENDER_STATUS()})')
            assert shot['quality']==0 and shot['calls']>0 and not shot['mismatch']
            turns.append(dict(target=[x,z],triangles=shot['triangles'],calls=shot['calls']))
        (out/'turn.json').write_text(json.dumps(turns,indent=2))
    drive=None
    if '--drive' in sys.argv:
        page.evaluate('squareRoute.pose=null;squareRoute.setQuality(0)')
        page.evaluate('squareRoute.drive()')
        page.wait_for_function('squareRoute.result',timeout=180000)
        drive=page.evaluate('squareRoute.result')
        assert drive['stopped'] and 25<=drive['travel']<=60,drive['travel']
        assert all(abs(p['z']-(1054+(p['x']-1080)*.10))<1 for p in drive['steps'])
    (out/'city.json').write_text(json.dumps(dict(views=data,errors=errors,drive=drive),indent=2))
    browser.close()
    server.shutdown()
    assert not errors, errors
    if '--drift' in sys.argv:
        lap=drift['report']
        assert lap['passes']==10 and lap['score']>0 and lap['score']==lap['record'] and lap['cleanup'] and lap['result']=='done',lap
        assert drift['first']==1 and drift['speed']>5 and abs(drift['slip'])>.17 and drift['ready'],drift
        assert drift['model']=='camaro' and drift['ordinary']==1.12 and drift['piers']>10 and not drift['atStart'] and not drift['blocked'],drift
    for v in data.values():
        assert len(set(v['near']+v['far']))==count and not v['mismatch'] and not v.get('stream',{}).get('wrong')
