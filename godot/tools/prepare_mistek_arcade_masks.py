"""Reproduce exact arcade source-owner masks without changing fallback geometry.
Run using the prior Godot project and matching original fm-data (world.js, outer.js,
city-stream-catalog.js) in the authorized source tree. Output is a separate scratch folder.
"""
import argparse,pathlib,json,shutil,subprocess,sys
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--fm-data',type=pathlib.Path,required=True);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);ap.add_argument('--side',choices=['east','west'],required=True);a=ap.parse_args()
p=a.project.resolve();r=a.output.resolve();src=a.fm_data.resolve();w=p/'world'
assert r!=p and not (r/'godot/world').exists(), 'Use a fresh scratch output'
(r/'godot/tools').mkdir(parents=True,exist_ok=True);(r/'godot/world').mkdir();(r/'fm-data').mkdir()
for f in ['pack.py','district.py','corridor.py','east.py','blocks.py','transport_geometry.py']:shutil.copy2(p/'tools'/f,r/'godot/tools'/f)
for f in ['region.fm','outer.fm','houses.fm']:shutil.copy2(w/f,r/'godot/world'/f)
for f in ['world.js','outer.js']:shutil.copy2(src/f,r/'fm-data'/f)
d=json.loads((src/'city-stream-catalog.js').read_text().split('=',1)[1].rstrip(';\n '));old={q['id']:q for q in d['targets']}
current=json.loads((w/'neighborhood.fm').read_text());base=list(current);assert len(base) in (768,771)
d['targets']=[None]*len(base)
for q in base:d['targets'][q[7]-1]=old.get(q[0],{'id':q[0],'kind':'outer','solid':False,'ring':None,'height':None})
assert all(q is not None for q in d['targets'])
capture=json.loads((a.capture/'mistek-square-arcades-capture.json').read_text());alls=sorted(set(x['owner'] for x in capture));east={'OB.47658510','OB.47678290','OB.47678336'};ids=[id for id in alls if (id in east)==(a.side=='east')];assert len(ids)==(3 if a.side=='east' else 12)
slots={id:len(base)+1+i for i,id in enumerate(ids)}
assert not set(ids)&{r['id'] for r in d['targets']}
for id in ids:d['targets'].append({'id':id,'kind':'outer','solid':False,'ring':None,'height':None})
(r/'fm-data/city-stream-catalog.js').write_text('window.FM_CITY_STREAM_CATALOG='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
(r/'slots.json').write_text(json.dumps(slots))
subs=json.loads((w/'suburbs.fm').read_text());blocks={k for k,rows in subs if any(i in rows for i in ids)}
assert blocks==({'suburb_7_22','suburb_7_23'} if a.side=='east' else {'suburb_6_22','suburb_6_23'})
f=r/'godot/tools/blocks.py';s=f.read_text();needle=' for (cx,cz),items in sorted(groups.items()):\n';assert needle in s;s=s.replace(needle,needle+'  if f"suburb_{cx}_{cz}" not in '+repr(blocks)+':continue\n',1);f.write_text(s)
subprocess.run([sys.executable,'-c','import east,numpy as np,zlib;y=np.frombuffer(zlib.decompress((east.out/\'outer.fm\').read_bytes()),\'<f4\').reshape(1921,3201);east.houses(y)'],cwd=r/'godot/tools',check=True)
for k in blocks:assert (r/'godot/world'/(k+'.fm')).read_bytes()==(w/(k+'.fm')).read_bytes(),k
print('Exact unchanged block geometries, distinct source owner masks:',len(ids))
