"""Bake lane distances alongside the existing urban asphalt distance field."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from shapely import LineString, get_coordinates, line_locate_point, line_interpolate_point, points
from collections import Counter

root=Path(__file__).resolve().parents[1]
world=json.loads(json.loads((root.parent/'fm-data/world.js').read_text().split('JSON.parse(')[1].split(');')[0]))
path=root/'world/streets.fm'
rows=world['roads']
widths=dict(secondary=6.8,tertiary=6.1,residential=5.1)
roads=set(widths)|{'secondary_link','tertiary_link','unclassified','service'}
nodes=Counter(tuple(p) for r in rows if r[1] in roads and not r[2] for p in r[4])
def paint(rgb):
    height,width,_=rgb.shape
    alpha=np.full((height,width),255,'u1')
    total=Counter()
    for r in rows:
        name,kind,bridge,surface,line,w,count=r[:7]
        if kind not in widths or bridge or r[18] in world['decks'] or len(line)<2:continue
        if surface not in ('','asphalt','concrete') or (kind=='residential' and count<2):continue
        w=w or (count*3.05 if count else widths[kind])
        lanes=int(count or 2)
        if lanes<2 or w/lanes<2.6:continue
        route=LineString(np.asarray(line)-[40,30])
        if route.length<12:continue
        x,z,u,v=route.buffer(w*.5+.7).bounds
        left,top=max(0,int(x*2)),max(0,int(z*2))
        right,bottom=min(width,int(u*2+1)),min(height,int(v*2+1))
        if left>=right or top>=bottom:continue
        j,i=np.nonzero(rgb[top:bottom,left:right,1]>130)
        i+=left;j+=top
        xy=np.column_stack([i,j])*.5+.25
        t=line_locate_point(route,points(xy))
        ref=get_coordinates(line_interpolate_point(route,t))
        tangent=get_coordinates(line_interpolate_point(route,t+.25))-get_coordinates(line_interpolate_point(route,np.maximum(0,t-.25)))
        delta=xy-ref
        d=(delta[:,0]*tangent[:,1]-delta[:,1]*tangent[:,0])/np.maximum(.001,np.linalg.norm(tangent,axis=1))
        keep=(np.abs(d)<w*.5)&(t>3.5)&(t<route.length-3.5)
        for p in line[1:-1]:
            if nodes[tuple(p)]>1:
                keep &= np.linalg.norm(xy-(np.array(p)-[40,30]),axis=1)>4.4
        if not keep.any():continue
        i,j,d,t=i[keep],j[keep],d[keep],t[keep]
        # Continuous alternating signed distance avoids subpixel dropout.
        step=w/lanes
        index=np.clip(np.rint((d+w*.5)/step),1,lanes-1)
        signed=(d+w*.5-index*step)*(-1.)**index
        alpha[j,i]=np.clip(120+signed*82,18,222).round().astype('u1')
        # B normally contains footpaths. Only use it inside opaque asphalt.
        inner=rgb[j,i,1]>244
        rgb[j[inner],i[inner],2]=np.clip(128+(1.65-abs(t[inner]%8-4))*330,0,255).astype('u1')
        total[name]+=len(i)
    print('Painted pixels',sum(total.values()),dict(total))
    return np.dstack((rgb,alpha))
if __name__=='__main__':
    source=np.array(Image.open(path))
    assert source.shape==(4032,4096,3),'Regenerate the original RGB field with streets.py first'
    Image.fromarray(paint(source)).save(path,'PNG',compress_level=4)
