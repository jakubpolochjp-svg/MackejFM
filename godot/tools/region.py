"""Use the existing dev/check-city.py test page and retain the actual terrain material."""
from pathlib import Path
src=Path('dev/check-city.py').read_text().split("    page.add_style_tag")[0]
src=src.replace("    page.goto(",'''    html=html.replace("  squareDetails(cityLook);","  window.atlas={};window.furniture=[];squareDetails(cityLook);").replace("o.rotation.y=angle;scene.add(o);return o;","o.rotation.y=angle;scene.add(o);window.furniture.push(o);return o;").replace("const m=new THREE.Mesh(geo,mat);m.name=side===", "window.atlas[side]=c;const m=new THREE.Mesh(geo,mat);m.name=side===").replace(marker,Path('godot/tools/region.js').read_text()+marker)
    page.goto(''')
src+="""
    import base64
    page.evaluate('squareRoute.pose=[1110,1064,1110,1045,2,4]')
    tiles,ground,land=page.evaluate('dumpCity()')
    print(tiles,flush=True)
    (out/'terrain.bin').write_bytes(base64.b64decode(ground))
    (out/'surface.jpg').write_bytes(base64.b64decode(land))
    browser.close()
    server.shutdown()
"""
exec(compile(src,'dev/check-city.py','exec'),{'__file__':str(Path('dev/check-city.py').resolve()),'__name__':'__main__'})
