"""Pavement from surveyed in-game bay and passage points, not a new OSM boundary."""
import json
from pathlib import Path
import numpy as np
from shapely import Polygon, Point, LineString, union_all, get_parts
from shapely.affinity import translate

root = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((root/path).read_text())

west = read("tools/mistek_west_arcades_qa.json")
east = read("tools/mistek_east_arcades_qa.json")
plaza = Polygon(read("world/mistek_square.json")["polygon"])
strips, probes = [], []
for row in west["sourceArcadeRoutes"]:
    free = np.array([s["pos"] for s in row["samples"] if s["free"]])
    a, b = free[-1], free[0]
    tangent = (b-a)/np.linalg.norm(b-a)
    normal = np.array([tangent[1],-tangent[0]])
    # Continue through shared piers. Width behind each walking line is
    # estimated; the public edge is measured from the arch entry probes.
    depth = max((np.array(p["entry"])-a)@normal for p in row["bays"])+.45
    # Link the northern three facades to the mapped pedestrian way in roads.fm.
    if row["id"] in (47487288,47487289,47487291):
        depth += 2.55
    a, b = a-.45*tangent, b+.45*tangent
    strips.append(Polygon([a-normal*1.65,b-normal*1.65,b+normal*depth,a+normal*depth]))
    probes.extend(free)
# Tržní 24 connects the two surveyed stretches via the documented footway.
link = LineString(west["sourcePublicWay"][1:3])
strips.append(link.buffer(1.75, cap_style="flat"))
for row in east["sourceArcadeRoutes"]:
    left, right = row["bays"]
    a, b = np.array(left["start"]), np.array(right["start"])
    axis = (b-a)/(right["u"]-left["u"])
    normal = (np.array(left["end"])-a)/2.1
    front = a-left["u"]*axis-.35*normal
    back = front+normal*(row["recess"]+1.25)
    strips.append(Polygon([front,front+axis,back+axis,back]))
    for bay in row["bays"]:
        probes.extend([bay["start"],bay["end"]])
paving = translate(union_all(strips),-1110,-1070).difference(plaza.buffer(.003, join_style="mitre"))
assert paving.is_valid and paving.intersection(plaza).area < .001
assert all(paving.union(plaza).buffer(.005).covers(Point(x-1110,y-1070)) for x,y in probes)
parts = list(get_parts(paving))
assert all(not p.interiors for p in parts)
out = dict(area=paving.area, polygons=[list(p.exterior.coords)[:-1] for p in parts])
(root/"world/arcade_paving.fm").write_text(json.dumps(out,separators=(",",":")))
print(len(parts),paving.area,len(probes))
