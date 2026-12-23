"""Build a self-contained game ZIP without source GLBs, LFS pointers or developer files."""
import re
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
html = root/'Frydek-Mistek.html'
loader = html.read_text(encoding='utf-8').partition('<script type="module">')[0]
scripts = set(re.findall(r"""(?<=["'])fm-data/[\w.-]+\.js""", loader))
if not {'fm-data/world.js','fm-data/revize.js','fm-data/weapons.js'} <= scripts:
    raise SystemExit('Incomplete game loader')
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
