"""Simulate two releases, a broken download and an unsaved Codespace edit."""
import tempfile
from pathlib import Path
import threading
import subprocess
import re
from urllib.request import build_opener, ProxyHandler
from urllib.error import HTTPError
import play

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    repo = root/'publisher'
    repo.mkdir()
    def git(*args):
        subprocess.run(['git',*args],cwd=repo,check=True)
    git('init','-q','-b','main')
    git('config','user.name','Local test')
    git('config','user.email','test@example.invalid')
    (repo/'fm-data').mkdir()
    (repo/play.GAME).write_text('<span id="squareVersion">Test</span><script src="fm-data/game.js?v=1"></script><script type="module">// "fm-data/name.js"\n</script>')
    asset = repo/'fm-data/game.js'
    def publish(text):
        asset.write_text(text)
        git('add','.')
        git('commit','-qm',text)
    publish('first')
    play.ROOT=root/'player'
    git('clone','-q',str(repo),str(play.ROOT))
    edit=play.ROOT/play.GAME
    edit.write_text('local edit')
    with play.ThreadingHTTPServer(('127.0.0.1',0),play.Game) as server:
        server.builds=play.Builds(tmp)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        def get(path):
            with build_opener(ProxyHandler({})).open(f'http://127.0.0.1:{server.server_port}'+path) as r:
                return r.read().decode()
        def link():
            return re.search('src="([^"]+)"',get('/'))[1]
        old=link()
        publish('second')
        new=link()
        assert old!=new and get(old)=='first' and get(new)=='second'
        git('rm','-q','fm-data/game.js')
        git('commit','-qm','incomplete')
        assert 'Aktualizace selhala' in get('/') and get(new)=='second'
        assert edit.read_text()=='local edit'
        try:
            get('/.git/config')
            raise AssertionError('Exposed checkout')
        except HTTPError as e:
            assert e.code==404
        server.shutdown()
