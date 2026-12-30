"""Generate patch-local life and a separately verified continuous vehicle loop
spanning two adjacent extensions. Both prior neighbour bundles stay immutable.
"""
import argparse,json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
import south_life as s

def run(source,inner_source,world,dest,neighbor,min_turn_radius=0.):
    world=Path(world);dest=Path(dest);neighbor=Path(neighbor)
    m=s.run(source,world,dest,inner_source,min_turn_radius)
    local=dest.parent
    hm=json.loads((local/'height/manifest.json').read_text())
    nmraw=(neighbor/'height/manifest.json').read_bytes();nm=json.loads(nmraw)
    nsraw=(neighbor/'surface/manifest.json').read_bytes();ns=json.loads(nsraw)
    nbraw=(neighbor/'buildings/manifest.json').read_bytes();nb=json.loads(nbraw)
    nlraw=(neighbor/'life/manifest.json').read_bytes();nl=json.loads(nlraw)
    assert nm['sourceSHA256']==hm['sourceSHA256']==m['sourceSHA256']
    assert ns['worldSourceSHA256']==m['worldSourceSHA256']
    assert hm['neighbors'][0]['heightManifestSHA256']==s.sha(nmraw)
    assert hm['neighbors'][0]['patch']==neighbor.name
    vertical=hm['rect'][0]==nm['rect'][0] and hm['rect'][2]==nm['rect'][2] and hm['rect'][3]==nm['rect'][1]
    horizontal=hm['rect'][1]==nm['rect'][1] and hm['rect'][3]==nm['rect'][3] and hm['rect'][0]==nm['rect'][2]
    assert vertical or horizontal
    raw=Path(source).read_bytes();iraw=Path(inner_source).read_bytes()
    data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    inner=json.loads(json.loads(iraw.decode().split('JSON.parse(')[1].split(');')[0]))
    data['r']+=inner['roads']
    combined=np.array([min(hm['rect'][0],nm['rect'][0]),min(hm['rect'][1],nm['rect'][1]),max(hm['rect'][2],nm['rect'][2]),max(hm['rect'][3],nm['rect'][3])],dtype=float)
    polys=[];trees=[];heights=[];masks=[]
    for base in [local,neighbor]:
        h=json.loads((base/'height/manifest.json').read_text())
        s.RECT=np.array(h['rect'],dtype=float);heights.append(s.patch_height(base))
        surface=json.loads((base/'surface/manifest.json').read_text())
        b=(base/'surface/roads.png').read_bytes();assert s.sha(b)==surface['files']['roads.png']['sha256']
        masks.append(np.array(Image.open(base/'surface/roads.png').convert('RGB')))
        bs=json.loads((base/'buildings/manifest.json').read_text())
        b=(base/'buildings/footprints.json').read_bytes();assert s.sha(b)==bs['sha256']
        doc=json.loads(b);scale=.01 if doc['units']=='centimetres' else .1
        polys.extend(np.array(r[2]).reshape(-1,2)*scale for r in doc['rows'])
        polys.extend(np.array(r[1]).reshape(-1,2)*scale for r in doc.get('innerBoundaryOwners',[]))
        life=dest if base==local else base/'life'
        lm=json.loads((life/'manifest.json').read_text())
        t=(life/'trees.json').read_bytes();assert s.sha(t)==lm['files']['trees.json']['sha256']
        trees+=json.loads(t)
    if vertical:
        assert np.array_equal(heights[0][-1],heights[1][0])
        h=np.vstack([heights[0],heights[1][1:]]);mask=np.vstack(masks)
    else:
        assert np.array_equal(heights[1][:,-1],heights[0][:,0])
        h=np.hstack([heights[1],heights[0][:,1:]]);mask=np.hstack([masks[1],masks[0]])
    s.RECT=combined;s.ADAPTIVE=True
    # Hold extra source polygons touching the combined region even where
    # one source owner had not been drawn, and avoid unverified rail.
    for row in data['b']:
        p=np.array(row[0]).reshape(-1,2)*.1
        if len(p)>2 and np.all(p.max(0)>=combined[:2]-3) and np.all(p.min(0)<=combined[2:]+3):polys.append(p)
    for row in inner['buildings']:
        p=np.array(row[2][0])
        if len(p)>2 and np.all(p.max(0)>=combined[:2]-3) and np.all(p.min(0)<=combined[2:]+3):polys.append(p)
    s.RAIL=[]
    for row in data['rl']:
        p=np.array(row[1]).reshape(-1,2)*.1
        if len(p)>1 and np.all(p.max(0)>=combined[:2]-5) and np.all(p.min(0)<=combined[2:]+5):s.RAIL.append(p)
    # The existing west loop is immutable and must not intersect this one.
    blob=(neighbor/'life/traffic.fm').read_bytes();assert s.sha(blob)==nl['files']['traffic.fm']['sha256']
    prior=[];offset=0
    import struct
    while offset<len(blob):
        length=struct.unpack_from('<I',blob,offset)[0];offset+=4
        p=np.frombuffer(blob,'<f4',count=length*3,offset=offset).reshape(-1,3)
        prior.append(cKDTree(p[:,[0,2]]+s.ORIGIN));offset+=length*12
    edges=s.linked_edges(data);accepted=set();paths=[];meta=[];miss=Counter()
    bank=distance_transform_edt(mask[:,:,0]<200);road=distance_transform_edt(mask[:,:,1]<100)
    tree_index=cKDTree(np.array(trees)[:,:2])
    axis=1 if vertical else 0
    seam=hm['rect'][3] if vertical else hm['rect'][0]
    for route,refs,ids in s.cycles(edges,accepted):
        p=s.smooth_loop(route)
        if p[:,axis].min()>=seam-5 or p[:,axis].max()<=seam+5:continue
        reason=None
        if not s.contained(p,4).all():reason='edge'
        elif s.mask_dist(p,bank).min()<3:reason='water'
        elif s.mask_dist(p,road).max()>1:reason='road'
        elif np.abs(s.heights(p,h)-np.roll(s.heights(p,h),1)).max()>.28:reason='grade'
        elif s.near_polygons(p,polys,2.55).any():reason='building'
        elif s.near_rail(p,3.2).any():reason='rail'
        elif tree_index.query(p)[0].min()<2.7:reason='tree'
        elif any(t.query(p)[0].min()<4.5 for t in prior):reason='other active loop proximity'
        elif np.min(np.linalg.norm(p-np.roll(p,1,axis=0),axis=1))<.18:reason='tight'
        if reason is None and min_turn_radius>0:
            prev=np.roll(p,1,axis=0);nxt=np.roll(p,-1,axis=0);a=p-prev;b=nxt-p
            cross=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
            radius=np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)*np.linalg.norm(nxt-prev,axis=1)/np.maximum(2*cross,1.e-8)
            if radius.min()<min_turn_radius:reason='curvature'
        if reason:miss[reason]+=1;continue
        path=np.column_stack([p[:,0]-1110,s.heights(p,h)+.024,p[:,1]-1070])
        paths.append(path);meta.append({'sourceRows':list(dict.fromkeys(refs)),'samples':len(p)})
        accepted.update(ids)
        if len(paths)>=1:break
    if not paths:
        print('No safe cross-seam vehicle cycle found; retaining local population only',len(edges),dict(miss))
        return m
    contents=s.pack(paths);(dest/'traffic.fm').write_bytes(contents)
    m['traffic']={'count':len(paths),'samples':sum(map(len,paths)),'routes':meta,'directedEdges':len(edges),'rejected':dict(miss),'crossSeam':True}
    if min_turn_radius>0:m['traffic']['minimumRadiusGateM']=min_turn_radius
    m['files']['traffic.fm']={'sha256':s.sha(contents),'bytes':len(contents)}
    m['trafficRect']=combined.tolist()
    m['trafficNeighbors']=[{'patch':neighbor.name,'rect':nm['rect'],'heightManifestSHA256':s.sha(nmraw),'surfaceManifestSHA256':s.sha(nsraw),'buildingManifestSHA256':s.sha(nbraw),'lifeManifestSHA256':s.sha(nlraw)}]
    (dest/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    print('CORRIDOR vehicles',m['traffic'])
    return m
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--source',required=True);a.add_argument('--world-source',required=True);a.add_argument('--world',required=True);a.add_argument('--out',required=True);a.add_argument('--neighbor',required=True);a.add_argument('--min-turn-radius',type=float,default=0.);p=a.parse_args();run(p.source,p.world_source,p.world,p.out,p.neighbor,p.min_turn_radius)
