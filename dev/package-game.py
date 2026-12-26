"""Build a self-contained game ZIP without source GLBs, LFS pointers or developer files."""
import re
import json
import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
html = root/'Frydek-Mistek.html'
loader = html.read_text(encoding='utf-8').partition('<script type="module">')[0]
scripts = set(re.findall(r"""(?<=["'])fm-data/[\w.-]+\.js""", loader))
if not {'fm-data/world.js','fm-data/revize.js','fm-data/weapons.js'} <= scripts:
    raise SystemExit('Incomplete game loader')
catalog='fm-data/city-stream-catalog.js'
if catalog in scripts:
    raw=(root/catalog).read_text(encoding='utf-8')
    prefix='window.FM_DATA.cityStream='
    if not raw.startswith(prefix):raise SystemExit('Invalid city stream catalog')
    for cell in json.loads(raw[len(prefix):].rstrip(';\n'))['cells']:
        name=cell['file']
        if not re.fullmatch(r'city-stream/cell-\d{3}-\d{3}-\d{2}\.js',name):
            raise SystemExit('Invalid city stream path')
        name='fm-data/'+name
        p=root/name
        if name in scripts or not p.is_file() or p.stat().st_size!=cell['bytes']:
            raise SystemExit('Missing or duplicate city stream data: '+name)
        with p.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=cell['sha256']:
                raise SystemExit('City stream checksum: '+name)
        scripts.add(name)
target = Path(sys.argv[1]) if len(sys.argv)>1 else root/'outputs/MackejFM.zip'
target.parent.mkdir(parents=True,exist_ok=True)
partial = target.with_suffix('.zip.part')
with ZipFile(partial,'w',ZIP_DEFLATED,compresslevel=5) as archive:
    for name in [html.name,'SPUSTIT_HRU.cmd',*sorted(scripts)]:
        source = root/name
        with source.open('rb') as stream:
            header = stream.read(80)
            if not header or header.startswith(b'version https://git-lfs'):
                raise SystemExit('Missing game data: '+name)
        archive.write(source,name)
with ZipFile(partial) as archive:
    bad = archive.testzip()
    if bad:
        raise SystemExit('Checksum failed: '+bad)
partial.replace(target)
print(target, len(scripts), 'scripts', target.stat().st_size, 'bytes')
