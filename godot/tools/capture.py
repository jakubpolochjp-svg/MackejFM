"""Use the existing dev/check-city.py test page and retain the actual terrain material."""
from pathlib import Path
src=Path('dev/check-city.py').read_text().split("    page.add_style_tag")[0]
src=src.replace("    page.goto(",'''    html=html.replace("  squareDetails(cityLook);","  window.atlas={};window.furniture=[];squareDetails(cityLook);").replace("o.rotation.y=angle;scene.add(o);return o;","o.rotation.y=angle;scene.add(o);window.furniture.push(o);return o;").replace("const m=new THREE.Mesh(geo,mat);m.name=side===", "window.atlas[side]=c;const m=new THREE.Mesh(geo,mat);m.name=side===").replace(marker,Path('godot/tools/snapshot.js').read_text()+marker)
    page.goto(''')
src+="""
    import base64
    page.evaluate('squareRoute.pose=[1110,1064,1110,1045,2,4]')
    print(page.evaluate('dumpCity()'),flush=True)
    (out/'land.jpg').write_bytes(base64.b64decode(page.evaluate("window.paving.toDataURL('image/jpeg',.94).split(',')[1]")))
    for k in page.evaluate('Object.keys(window.capture)'):
        (out/(k+'.json')).write_text(page.evaluate('k=>JSON.stringify(window.capture[k])',k))
    browser.close()
    server.shutdown()
"""
exec(compile(src,'dev/check-city.py','exec'),{'__file__':str(Path('dev/check-city.py').resolve()),'__name__':'__main__'})
