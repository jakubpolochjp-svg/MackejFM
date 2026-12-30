"""Reproduce the two owner masks from the actual original base-map geometry."""
import argparse,pathlib,json,shutil,subprocess,sys
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--fm-data',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args()
p=a.project.resolve();r=a.output.resolve();src=a.fm_data.resolve();w=p/'world'
assert r!=p and not (r/'godot/world').exists()
(r/'godot/tools').mkdir(parents=True,exist_ok=True);(r/'godot/world').mkdir();(r/'fm-data').mkdir()
for f in ['pack.py','district.py','corridor.py','east.py','blocks.py','transport_geometry.py']:shutil.copy2(p/'tools'/f,r/'godot/tools'/f)
for f in ['region.fm','outer.fm','houses.fm']:shutil.copy2(w/f,r/'godot/world'/f)
for f in ['world.js','outer.js']:shutil.copy2(src/f,r/'fm-data'/f)
d=json.loads((src/'city-stream-catalog.js').read_text().split('=',1)[1].rstrip(';\n '));old={q['id']:q for q in d['targets']}
current=json.loads((w/'neighborhood.fm').read_text())
assert len(current)==784 and {q[7] for q in current}==set(range(1,785))
d['targets']=[None]*784
for q in current:d['targets'][q[7]-1]=old.get(q[0],{'id':q[0],'kind':'outer','solid':False,'ring':None,'height':None})
assert all(q is not None for q in d['targets'])
ids=['BU.29839942','BU.29274654'];slots=dict(zip(ids,[785,786]));assert not set(ids)&{r['id'] for r in d['targets']}
for id in ids:d['targets'].append({'id':id,'kind':'outer','solid':False,'ring':None,'height':None})
(r/'fm-data/city-stream-catalog.js').write_text('window.FM_CITY_STREAM_CATALOG='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n')
(r/'slots.json').write_text(json.dumps(slots))
blocks={k for k,rows in json.loads((w/'blocks.fm').read_text()) if any(i in rows for i in ids)}
assert blocks=={'block_11_9','block_13_8'}
f=r/'godot/tools/blocks.py';s=f.read_text();needle=' for (cx,cz),items in sorted(groups.items()):\n';assert needle in s;s=s.replace(needle,needle+'  if f"block_{cx}_{cz}" not in '+repr(blocks)+':continue\n',1);f.write_text(s)
subprocess.run([sys.executable,'blocks.py'],cwd=r/'godot/tools',check=True)
for k in blocks:assert (r/'godot/world'/(k+'.fm')).read_bytes()==(w/(k+'.fm')).read_bytes(),k
print('Two exact byte-identical fallback blocks; only owner mask slots 785/786 change.')
