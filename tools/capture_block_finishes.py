"""Bake the project's own tileTexture and polPlaster Canvas functions as neutral modulation maps."""
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[2]
html=(base/'Frydek-Mistek.html').read_text()
def function(name):
    start=html.index('function '+name+'(')
    return html[start:html.index('\n}',start)+2]
source='\n'.join(map(function,['rng','polPlaster','tileTexture']))
with sync_playwright() as runtime:
    browser=runtime.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
    page=browser.new_page()
    # Reflect the plaster vertically so adjacent storeys share the same edge.
    images=page.evaluate("""() => {
        const texture=c=>c;
        """+source+"""
        const tile=tileTexture('#808080');
        const c=document.createElement('canvas');c.width=256;c.height=512;
        const g=c.getContext('2d');
        polPlaster(g,256,256,'#808080',rng(35));
        g.save();g.translate(0,512);g.scale(1,-1);g.drawImage(c,0,0,256,256,0,0,256,256);g.restore();
        return [tile,c].map(img=>img.toDataURL().split(',')[1]);
    }""")
    browser.close()
for name,encoded in zip(['roof_tiles','plaster_grain'],images):
    data=base64.b64decode(encoded)
    assert data.startswith(b'\x89PNG')
    (base/'godot/world'/(name+'.fm')).write_bytes(data)
    print(name,len(data))
