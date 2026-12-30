"""Generate bounded vegetation, vehicle loops and pedestrian paths from the
existing public outer map. No new map access or invented road connections.
"""
import argparse,json,hashlib,math,struct,zlib
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter1d,map_coordinates
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

RECT=np.array([5160.,3102.,6184.,3870.])
RAIL=[]
ADAPTIVE=False
ORIGIN=np.array([1110.,1070.])
KINDS={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','residential','unclassified','living_street'}
WALK={'path','footway','pedestrian'}
def sha(b):return hashlib.sha256(b).hexdigest()
def contained(p,margin=0):return np.all((p>=RECT[:2]+margin)&(p<=RECT[2:]-margin),axis=-1)
def mask_dist(points,dist):
    p=np.asarray(points)-RECT[:2]
    x=np.clip(np.floor(p[:,0]).astype(int),0,dist.shape[1]-1)
    z=np.clip(np.floor(p[:,1]).astype(int),0,dist.shape[0]-1)
    return dist[z,x]
def near_polygons(points,polys,margin):
    pts=np.asarray(points)
    result=np.zeros(len(pts),bool)
    for p in polys:
        low=p.min(0)-margin;high=p.max(0)+margin
        hit=np.flatnonzero((~result)&np.all((pts>=low)&(pts<=high),axis=1))
        if not len(hit):continue
        q=pts[hit];inside=np.zeros(len(q),bool);near=np.zeros(len(q),bool)
        for a,b in zip(p,np.roll(p,-1,axis=0)):
            v=b-a;norm=v@v
            if norm<1e-10:continue
            u=np.clip(((q-a)@v)/norm,0,1)
            near|=np.sum((q-a-u[:,None]*v)**2,axis=1)<margin**2
            if abs(v[1])>1e-12:
                inside^=((a[1]>q[:,1])!=(b[1]>q[:,1])) & (q[:,0]<a[0]+(q[:,1]-a[1])*v[0]/v[1])
        result[hit]=near|inside
    return result
def patch_height(base):
    h=np.zeros((int((RECT[3]-RECT[1])/2)+1,int((RECT[2]-RECT[0])/2)+1),np.float32)
    for t in json.loads((base/'height/manifest.json').read_text())['tiles']:
        packed=(base/'height'/t['file']).read_bytes();assert sha(packed)==t['sha256']
        raw=zlib.decompress(packed);assert sha(raw)==t['rawSHA256']
        x=int((t['x']-RECT[0])//2);z=int((t['z']-RECT[1])//2)
        h[z:z+49,x:x+65]=np.frombuffer(raw,'<f4').reshape(49,65)
    return h
def heights(points,h):
    p=(points-RECT[:2])/2
    return map_coordinates(h,[p[:,1],p[:,0]],order=1,mode='nearest')
def near_rail(points,margin):
    # Hold routes near unimplemented rail infrastructure; no inferred
    # crossings or flyovers. Compare segment distances, not closed rings.
    pts=np.asarray(points);near=np.zeros(len(pts),bool)
    for line in RAIL:
        for a,b in zip(line,line[1:]):
            low=np.minimum(a,b)-margin;high=np.maximum(a,b)+margin
            hit=np.flatnonzero((~near)&np.all((pts>=low)&(pts<=high),axis=1))
            if not len(hit):continue
            q=pts[hit];v=b-a;norm=v@v
            if norm<1e-10:continue
            u=np.clip(((q-a)@v)/norm,0,1)
            near[hit]=np.sum((q-a-u[:,None]*v)**2,axis=1)<margin**2
    return near
def trees(data,polys,mask,old):
    rows=[r for r in data['t'] if contained(np.array(r[:2]),5)]
    points=np.array([r[:2] for r in rows])
    road_dist=distance_transform_edt((mask.max(axis=2)<64))
    good=mask_dist(points,road_dist)>=3.
    good&=~near_polygons(points,polys,2.4)
    if RAIL:good&=~near_rail(points,4.)
    if len(old):good&=cKDTree(old).query(points)[0]>4.
    counts=Counter();chosen=[]
    for r,p,ok in zip(rows,points,good):
        if not ok:continue
        cell=tuple(np.floor((p-ORIGIN)/48).astype(int))
        if counts[cell]>=10:continue
        if chosen and np.min(np.linalg.norm(np.array(chosen)[:,:2]-p,axis=1))<4.5:continue
        chosen.append(r);counts[cell]+=1
    # Maintain the earlier 30% source-density reduction without emptying
    # a whole street or grove. Select one per cell in round-robin order.
    bycell=defaultdict(list)
    for r in chosen:bycell[tuple(np.floor((np.array(r[:2])-ORIGIN)/48).astype(int))].append(r)
    cap=int(len(rows)*.70);selected=[]
    while len(selected)<cap and any(bycell.values()):
        for cell in sorted(bycell):
            if bycell[cell] and len(selected)<cap:selected.append(bycell[cell].pop(0))
    counts=Counter(tuple(np.floor((np.array(r[:2])-ORIGIN)/48).astype(int)) for r in selected)
    return selected,{'candidate':len(rows),'afterClearance':int(good.sum()),'accepted':len(selected),'maxPer48mCell':max(counts.values(),default=0)}
def linked_edges(data):
    edges={}
    for row in data['r']:
        kind=row[1]
        if kind not in KINDS or row[2] or row[8] or row[9] in ('private','no'):continue
        p=[(round(a,1),round(b,1)) for a,b in row[4]]
        one=row[13] in ('yes','1','-1') or row[12]=='roundabout'
        if row[13]=='-1':p.reverse()
        lane=0. if one and (row[6] or 1)<=1 else (1.22 if kind in ('residential','unclassified','living_street') else 1.55)
        for a,b in zip(p,p[1:]):
            if not (contained(np.array(a),5) and contained(np.array(b),5)) or math.dist(a,b)<.15:continue
            edges[a,b]=(lane,str(row[-1]))
            if not one:edges[b,a]=(lane,str(row[-1]))
    return edges
def cycles(edges,accepted=None):
    look=defaultdict(list);arr=list(edges)
    for i,(a,b) in enumerate(arr):look[a].append(i)
    costs=[];rows=[];cols=[]
    for i,(a,b) in enumerate(arr):
        for j in look[b]:
            c=arr[j][1]
            if a==c:continue
            cos=np.dot(np.subtract(b,a),np.subtract(c,b))/math.dist(a,b)/math.dist(b,c)
            if cos<-.70:continue
            costs.append(math.dist(b,c)+14*(1-cos));rows.append(i);cols.append(j)
    graph=csr_matrix((costs,(rows,cols)),shape=(len(arr),len(arr)));back=graph.T.tocsr()
    covered=set() if accepted is None else accepted
    seen=set()
    for i in sorted(range(len(arr)),key=lambda i:-math.dist(*arr[i])):
        if i in covered:continue
        prev=back.indices[back.indptr[i]:back.indptr[i+1]]
        if not len(prev):continue
        dist,pred=dijkstra(graph,indices=i,return_predecessors=True,limit=3400)
        j=prev[np.argmin(dist[prev])]
        if not np.isfinite(dist[j]):continue
        ids=[]
        while j!=i:
            ids.append(j);j=pred[j]
        ids.append(i);ids.reverse()
        if len(set(ids)-covered)<2:continue
        route=[(*arr[k][0],edges[arr[k]][0]) for k in ids]
        length=sum(math.dist(*arr[k]) for k in ids)
        if length<145 or len(set(r[:2] for r in route))!=len(route):continue
        signature=frozenset(ids)
        if signature in seen:continue
        seen.add(signature)
        yield route,[edges[arr[k]][1] for k in ids],ids
        if accepted is None:covered.update(ids)
def smooth_loop(route):
    p=np.array(route+[route[0]]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
    t=np.linspace(0,d[-1],round(d[-1]),endpoint=False)
    x,z,off=[np.interp(t,d,a) for a in p.T]
    smooth=lambda a,s:gaussian_filter1d(a,s,mode='wrap')
    x,z=smooth(x,2.4),smooth(z,2.4)
    dx,dz=np.roll(x,-1)-np.roll(x,1),np.roll(z,-1)-np.roll(z,1)
    f=smooth(off,3)/np.maximum(.05,np.hypot(dx,dz))
    return np.column_stack([smooth(x-f*dz,1.3),smooth(z+f*dx,1.3)])
def samples(line):
    p=np.array(line);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.arange(1,d[-1]-1.,1.)
    return np.column_stack([np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])])
def vehicle_routes(data,h,mask,polys,trees):
    edges=linked_edges(data);miss=Counter();paths=[];meta=[]
    bank=distance_transform_edt(mask[:,:,0]<200)
    road=distance_transform_edt(mask[:,:,1]<100)
    accepted=set() if ADAPTIVE else None
    for r,refs,ids in cycles(edges,accepted):
        p=smooth_loop(r)
        if not contained(p,4).all():miss['edge']+=1;continue
        if mask_dist(p,bank).min()<3.:miss['water']+=1;continue
        if mask_dist(p,road).max()>1.:miss['road']+=1;continue
        y=heights(p,h)
        if np.abs(y-np.roll(y,1)).max()>.28:miss['grade']+=1;continue
        if near_polygons(p,polys,2.55).any():miss['building']+=1;continue
        if RAIL and near_rail(p,3.2).any():miss['unverifiedRailCrossing']+=1;continue
        if len(trees) and cKDTree(np.array(trees)[:,:2]).query(p)[0].min()<2.7:miss['tree']+=1;continue
        if np.min(np.linalg.norm(p-np.roll(p,1,axis=0),axis=1))<.18:miss['tight']+=1;continue
        paths.append(np.column_stack([p[:,0]-1110,y+.024,p[:,1]-1070]))
        meta.append({'sourceRows':list(dict.fromkeys(refs)),'samples':len(p)})
        if accepted is not None:
            accepted.update(ids)
            if len(paths)>=8:break
    return paths,meta,{'directedEdges':len(edges),'rejected':dict(miss)}
def pedestrian_paths(data,h,mask,polys,trees):
    paths=[];meta=[];bank=distance_transform_edt(mask[:,:,0]<200)
    pathmask=distance_transform_edt(mask[:,:,2]<64)
    for row in data['r']:
        if row[1] not in WALK or row[2] or row[8] or row[9] in ('private','no') or row[14]=='crossing' or len(row[4])<2:continue
        p=samples(row[4])
        if len(p)<16:continue
        good=contained(p,4)&(mask_dist(p,bank)>1.2)&(mask_dist(p,pathmask)<2.)
        good&=~near_polygons(p,polys,.65)
        if RAIL:good&=~near_rail(p,1.8)
        if len(trees):good&=cKDTree(np.array(trees)[:,:2]).query(p)[0]>.82
        y=heights(p,h);good[1:]&=np.abs(np.diff(y))<.24
        for start,end in np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2):
            if end-start>=16:
                paths.append(np.column_stack([p[start:end,0]-1110,y[start:end]+.025,p[start:end,1]-1070]))
                meta.append({'sourceRow':str(row[-1]),'class':row[1],'samples':int(end-start)})
    return paths,meta
def pack(paths):
    return b''.join(struct.pack('<I',len(p))+np.asarray(p,dtype='<f4').tobytes() for p in paths)
def run(source,world,out,world_source=None,min_turn_radius=0.):
    global RECT,RAIL,ADAPTIVE
    raw=Path(source).read_bytes();data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    world=Path(world);out=Path(out);base=out.parent
    hm=json.loads((base/'height/manifest.json').read_text());assert hm['sourceSHA256']==sha(raw)
    RECT=np.array(hm['rect'],dtype=float);RAIL=[];ADAPTIVE=False
    sm=json.loads((base/'surface/manifest.json').read_text());assert sm['sourceSHA256']==sha(raw)
    inner=None
    if 'worldSourceSHA256' in sm:
        assert world_source is not None
        iraw=Path(world_source).read_bytes();assert sha(iraw)==sm['worldSourceSHA256']
        inner=json.loads(json.loads(iraw.decode().split('JSON.parse(')[1].split(');')[0]))
        ADAPTIVE=True
        data['r']=data['r']+inner['roads']
        for row in data['rl']:
            points=np.array(row[1]).reshape(-1,2)*.1
            if len(points)>1 and np.all(points.max(0)>=RECT[:2]-5) and np.all(points.min(0)<=RECT[2:]+5):RAIL.append(points)
    bm=json.loads((base/'buildings/manifest.json').read_text());assert bm['sourceSHA256']==sha(raw)
    buildings=(base/'buildings/footprints.json').read_bytes();assert sha(buildings)==bm['sha256']
    building_doc=json.loads(buildings)
    scale=.01 if building_doc.get('units')=='centimetres' else .1
    polys=[np.array(r[2]).reshape(-1,2)*scale for r in building_doc['rows']]
    if building_doc['schema']==2:
        assert inner is not None and building_doc['worldSourceSHA256']==sm['worldSourceSHA256']
        polys.extend(np.array(r[1]).reshape(-1,2)*scale for r in building_doc.get('innerBoundaryOwners',[]))
        # Prefer the same inner-map samples as the original city; the
        # 4.5 m tree thinning will reject near duplicates from the outer set.
        data['t']=inner['trees']+data['t']
    # Include held building footprints for clearance even though not rendered.
    for r in data['b']:
        p=np.array(r[0]).reshape(-1,2)*.1
        if 'OB.'+str(r[-1]) in bm['held']:polys.append(p)
        elif inner is not None and len(p)>2 and np.all(p.max(0)>=RECT[:2]-3) and np.all(p.min(0)<=RECT[2:]+3) and not contained(p,0).all():polys.append(p)
    if inner is not None:
        for row in inner['buildings']:
            p=np.array(row[2][0])
            if len(p)>2 and np.all(p.max(0)>=RECT[:2]-3) and np.all(p.min(0)<=RECT[2:]+3):polys.append(p)
    roadbytes=(base/'surface/roads.png').read_bytes();assert sha(roadbytes)==sm['files']['roads.png']['sha256']
    mask=np.array(Image.open(base/'surface/roads.png').convert('RGB'))
    old_rows=json.loads((world/'groves.fm').read_text())+json.loads((world/'nature.fm').read_text())[2]
    if building_doc['schema']==2:
        for path in (world/'patches').glob('*/life/trees.json'):
            other=json.loads((path.parent/'manifest.json').read_text())
            if not np.array_equal(other['rect'],RECT):old_rows+=json.loads(path.read_text())
    old=np.array([r[:2] for r in old_rows])
    selected,tmeta=trees(data,polys,mask,old)
    h=patch_height(base)
    vehicles,vmeta,vstats=vehicle_routes(data,h,mask,polys,selected)
    if min_turn_radius>0:
        # A kinematic NPC could follow a cusp that the player's actual
        # wheelbase cannot. Hold such candidates instead of inventing turns.
        keep=[];tight=[]
        for i,route in enumerate(vehicles):
            p=np.asarray(route)[:,[0,2]].astype(float)
            prev=np.roll(p,1,axis=0);nxt=np.roll(p,-1,axis=0)
            a=p-prev;b=nxt-p
            cross=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
            radius=np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)*np.linalg.norm(nxt-prev,axis=1)/np.maximum(2*cross,1.e-8)
            worst=float(radius.min())
            if worst<min_turn_radius:tight.append({**vmeta[i],'minimumRadiusM':round(worst,3)})
            else:keep.append(i)
        vehicles=[vehicles[i] for i in keep];vmeta=[vmeta[i] for i in keep]
        vstats['heldTightCurvatureCandidates']=tight
        vstats['minimumRadiusGateM']=min_turn_radius
    if ADAPTIVE:
        # Only activate mutually separated vehicle loops in the newly
        # opened area until its shared junctions have been upgraded.
        keep=[];held=[]
        for i in sorted(range(len(vehicles)),key=lambda i:-len(vehicles[i])):
            p=vehicles[i][:,[0,2]]
            if any(cKDTree(vehicles[j][:,[0,2]]).query(p)[0].min()<4.5 for j in keep):
                held.append(vmeta[i])
            else:keep.append(i)
        vehicles=[vehicles[i] for i in keep];vmeta=[vmeta[i] for i in keep]
        vstats['heldSharedLoopCandidates']=held
    people,pmeta=pedestrian_paths(data,h,mask,polys,selected)
    out.mkdir(parents=True,exist_ok=True)
    treebytes=json.dumps(selected,separators=(',',':')).encode()
    files={'trees.json':treebytes,'traffic.fm':pack(vehicles),'footpaths.fm':pack(people)}
    for name,payload in files.items():(out/name).write_bytes(payload)
    manifest={'schema':1,'sourceSHA256':sha(raw),'rect':RECT.tolist(),'buildingSHA256':bm['sha256'],'surfaceSHA256':sha(roadbytes),'trees':tmeta,'traffic':{'count':len(vehicles),'samples':sum(map(len,vehicles)),'routes':vmeta,**vstats},'footpaths':{'count':len(people),'samples':sum(map(len,people)),'routes':pmeta},'files':{n:{'sha256':sha(v),'bytes':len(v)} for n,v in files.items()}}
    if inner is not None:manifest['worldSourceSHA256']=sm['worldSourceSHA256']
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('trees',tmeta,'vehicles',len(vehicles),sum(map(len,vehicles)),vstats,'people',len(people),sum(map(len,people)))
    return manifest
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--source',required=True);a.add_argument('--world',required=True);a.add_argument('--world-source');a.add_argument('--out',required=True);a.add_argument('--min-turn-radius',type=float,default=0.);p=a.parse_args();run(p.source,p.world,p.out,p.world_source,p.min_turn_radius)
