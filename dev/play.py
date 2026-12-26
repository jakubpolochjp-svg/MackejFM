"""Private Codespaces launcher. Fetch on navigation, never change the checkout."""
import hashlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import threading
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
GAME = 'Frydek-Mistek.html'
BRANCH = 'main'


def git(*args, timeout=90):
    return subprocess.check_output(['git', *args], cwd=ROOT, timeout=timeout,
        env={**os.environ, 'GIT_TERMINAL_PROMPT':'0', 'GIT_LFS_SKIP_SMUDGE':'1'})


class Builds:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.lock = threading.Lock()
        self.current = None
        self.assets = {}

    def prepare(self, ref):
        rev = git('rev-parse', '--verify', ref+'^{commit}').decode().strip()
        if self.current and rev == self.current[0]:
            return self.current
        page = git('show', rev+':'+GAME)
        files = {}
        for line in git('ls-tree', '-r', rev, 'fm-data').decode().splitlines():
            info, name = line.split('\t', 1)
            if not re.fullmatch(r'fm-data/(?:[\w.-]+\.js|city-stream/cell-\d{3}-\d{3}-\d{2}\.js)', name) or not info.startswith('100'):
                continue
            oid = info.split()[-1]
            path = self.folder / oid
            if not path.exists():
                blob = git('cat-file','blob',oid)
                if blob.startswith(b'version https://git-lfs.github.com/spec/'):
                    digest = re.search(rb'oid sha256:([a-f0-9]{64})',blob)
                    if not digest:
                        raise ValueError('Bad LFS pointer')
                    sha = digest[1].decode()
                    source = ROOT / git('rev-parse','--git-path','lfs/objects').decode().strip() / sha[:2] / sha[2:4] / sha
                    if not source.exists():
                        git('lfs','fetch','--include='+name,'origin',rev,timeout=240)
                    blob = source.read_bytes()
                    if hashlib.sha256(blob).hexdigest()!=sha:
                        raise ValueError('Incomplete LFS asset')
                temp = path.with_suffix('.tmp')
                temp.write_bytes(blob)
                temp.replace(path)
            files[name] = path
        # Pin every script to its content, including deferred weapon downloads.
        # Only allow game files. Never expose the checkout or arbitrary git objects.
        def pin(match):
            name = match[0].decode()
            if name not in files:
                raise ValueError('Missing game data: '+name)
            path = files[name]
            uri = '/build/'+path.name+'/'+name
            self.assets[uri] = path
            return uri.encode()
        # The module also contains documentation examples of fictitious URLs.
        head,marker,module = page.partition(b'<script type="module">')
        head,count = re.subn(rb"""(?<=["'])fm-data/[\w.-]+\.js""",pin,head)
        # The city catalog names lazy classic scripts. Pin each to its
        # exact revision, so existing sessions still work after an update.
        catalog = files.get('fm-data/city-stream-catalog.js')
        if catalog:
            raw = catalog.read_text(encoding='utf-8')
            prefix = 'window.FM_DATA.cityStream='
            if not raw.startswith(prefix):
                raise ValueError('Invalid city stream catalog')
            cells = json.loads(raw[len(prefix):].rstrip(';\n'))['cells']
            urls = {}
            for c in cells:
                name = c['file']
                if not re.fullmatch(r'city-stream/cell-\d{3}-\d{3}-\d{2}\.js', name) or name in urls:
                    raise ValueError('Invalid/duplicate city stream file')
                full = 'fm-data/'+name
                path = files.get(full)
                if not path or path.stat().st_size != c['bytes']:
                    raise ValueError('Missing city stream data: '+full)
                with path.open('rb') as f:
                    if hashlib.file_digest(f,'sha256').hexdigest()!=c['sha256']:
                        raise ValueError('City stream checksum: '+full)
                uri = '/build/'+path.name+'/'+full
                self.assets[uri] = path
                urls[name] = uri
            # Catalog names are restricted to ASCII safe relative paths.
            head += b'<script>window.FM_CITY_STREAM_URLS='+json.dumps(urls,separators=(',',':')).encode('ascii')+b';</script>\n'
        page = head+marker+module
        if count < 1:
            raise ValueError('No game scripts')
        self.current = rev,page
        return self.current

    def latest(self):
        with self.lock:
            try:
                git('fetch','--no-tags','origin',f'refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}')
                return self.prepare('refs/remotes/origin/'+BRANCH),False
            except (OSError,ValueError,subprocess.SubprocessError) as error:
                print('Aktualizace se nezdařila',error,flush=True)
                return self.current or self.prepare('HEAD'),True


class Game(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlsplit(self.path).path
        if route == '/ready':
            self.reply(b'MackejFM','text/plain')
        elif route in ('/', '/'+GAME, '/index.html'):
            try:
                (rev,page),offline = self.server.builds.latest()
            except (OSError,ValueError,subprocess.SubprocessError):
                self.send_error(503,'Game download failed. Reload to retry.')
                return
            note = (' · Aktualizace selhala, záložní verze' if offline else '')+' · '+rev[:7]
            page = re.sub(rb'(<span id="squareVersion">[^<]*</span>)',
                          lambda m: m[0]+note.encode(),page,count=1)
            self.reply(page,'text/html; charset=utf-8')
        elif route in self.server.builds.assets:
            path = self.server.builds.assets[route]
            self.send_response(200)
            self.send_header('Content-Type','application/javascript')
            self.send_header('Cache-Control','private, max-age=31536000, immutable')
            self.send_header('Content-Length',str(path.stat().st_size))
            self.end_headers()
            with path.open('rb') as src:
                shutil.copyfileobj(src,self.wfile)
        else:
            self.send_error(404)

    def reply(self, body, mime):
        self.send_response(200)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder, ThreadingHTTPServer(('127.0.0.1',8173),Game) as server:
        server.builds = Builds(folder)
        server.serve_forever()
