"""Generate a patch touching the baked city and previously checked patches.
Both existing assets remain immutable. Heights are exact on both seams; the
surface atlas explicitly audits the single shared-corner colour conflict.
"""
import argparse,json,zlib,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from extension_patch import run as base_run,side,orient,unorient,baked_seam,old_overlap,expand_overlap,sha,OLD,HALO,STEP
from patch_height import blend_north,make_tiles,verify_tiles
from patch_surface import render,runs

def load_grid(path):
    path=Path(path);raw=(path/'manifest.json').read_bytes();m=json.loads(raw)
    r=m['rect'];width=(r[2]-r[0])//2+1;height=(r[3]-r[1])//2+1
    grid=np.full((height,width),np.nan,dtype='<f4')
    for t in m['tiles']:
        packed=(path/t['file']).read_bytes();assert sha(packed)==t['sha256']
        buf=zlib.decompress(packed);assert sha(buf)==t['rawSHA256']
        data=np.frombuffer(buf,'<f4').reshape(49,65)
        x=(t['x']-r[0])//2;z=(t['z']-r[1])//2
        prev=grid[z:z+49,x:x+65];known=np.isfinite(prev)
        assert np.array_equal(prev[known],data[known])
        prev[:]=data
    assert np.isfinite(grid).all()
    return m,raw,grid
def add_neighbor(source,world_source,world,dest,rect,neighbor):
    dest=Path(dest);neighbor=Path(neighbor);base_edge=side(rect)
    hm,_,grid=load_grid(dest/'height')
    nm,nraw,ngrid=load_grid(neighbor/'height')
    nr=tuple(nm['rect']);ne=side(rect,nr)
    assert ne!=base_edge and nm['sourceSHA256']==hm['sourceSHA256']
    old_base=orient(grid,base_edge)[0].copy()
    prior_h=hm.get('neighbors',[])
    assert all(r['seamSide']!=ne for r in prior_h)
    prior_edges={r['seamSide']:orient(grid,r['seamSide'])[0].copy() for r in prior_h}
    nseam=baked_seam(ngrid,rect,ne,2,True,nr)
    a=orient(grid,ne);correction=float(np.abs(a[0]-nseam).max())
    result=unorient(blend_north(a,nseam),ne)
    assert np.array_equal(orient(result,base_edge)[0],old_base),'incompatible shared corner'
    assert np.array_equal(orient(result,ne)[0],nseam)
    for edge,border in prior_edges.items():assert np.array_equal(orient(result,edge)[0],border),'new seam modifies verified neighbor'
    tiles=make_tiles(result,dest/'height',rect)
    hm['tiles']=tiles;hm['exactSharedTileEdges']=verify_tiles(dest/'height',tiles,result,rect)
    hm['heightMinM']=float(result.min());hm['heightMaxM']=float(result.max())
    hm['adjacentHeightDeltaMaxM']=float(max(np.abs(np.diff(result,axis=0)).max(),np.abs(np.diff(result,axis=1)).max()))
    hm['neighbors']=prior_h+[{'patch':neighbor.name,'rect':nr,'seamSide':ne,'heightManifestSHA256':sha(nraw),'exactOldSeamSamples':len(nseam),'correctionMaxM':correction}]
    (dest/'height/manifest.json').write_text(json.dumps(hm,indent=2)+'\n')

    # Match the previous patch surface at the second seam, using both
    # source road sets exactly as the baked old surface did.
    raw=Path(source).read_bytes();inner_raw=Path(world_source).read_bytes()
    data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    inner=json.loads(json.loads(inner_raw.decode().split('JSON.parse(')[1].split(');')[0]))
    merged=dict(data);merged['r']=data['r']+inner['roads'];merged['w']=data['w']+[(np.asarray(row,dtype=float)*10).reshape(-1).tolist() for row in inner['water']]
    sm=json.loads((dest/'surface/manifest.json').read_text())
    nsraw=(neighbor/'surface/manifest.json').read_bytes();ns=json.loads(nsraw)
    assert ns['sourceSHA256']==sm['sourceSHA256']
    if 'worldSourceSHA256' in ns:assert ns['worldSourceSHA256']==sm['worldSourceSHA256']
    else:
        # Older south14 was generated from outer source only. The inner
        # source must make no difference along this boundary before joining.
        _,outer_mask=render(data,expand_overlap(rect,ne))
        _,merged_mask=render(merged,expand_overlap(rect,ne))
        assert np.array_equal(outer_mask,merged_mask),'inner map differs from legacy neighbour'
    for name in ['roads.png','fields.png']:
        assert sha((neighbor/'surface'/name).read_bytes())==ns['files'][name]['sha256']
    _,f=render(merged,expand_overlap(rect,ne))
    f=orient(f,ne)
    old_road=np.asarray(Image.open(neighbor/'surface/roads.png').convert('RGB'))
    overlap=old_overlap(old_road,rect,ne,nr)
    delta=np.abs(overlap.astype(int)-f[:HALO].astype(int))
    equal=np.all(delta==0,axis=2)
    field=np.asarray(Image.open(dest/'surface/roads.png').convert('RGB'))
    new_side=orient(field,ne)
    interior_delta=np.abs(new_side.astype(int)-f[HALO:].astype(int))
    assert interior_delta.max()<=1
    before=overlap[-1];after=new_side[0]
    pairs={}
    for name,ch,threshold in [('road',1,128),('walk',2,128),('water',0,230)]:
        a=before[:,ch]>=threshold;b=after[:,ch]>=threshold
        pairs[name]={'old':runs(a),'new':runs(b),'paired':runs(a&b)}
    land=np.array(Image.open(dest/'surface/fields.png').convert('RGB'))
    base_border=orient(land,base_edge)[0].copy()
    prior_s=sm.get('neighbors',[])
    earlier_land={r['seamSide']:orient(land,r['seamSide'])[0].copy() for r in prior_s}
    nland=np.asarray(Image.open(neighbor/'surface/fields.png').convert('RGB'))
    nborder=baked_seam(nland,rect,ne,2,False,nr)
    l=orient(land,ne)
    for j in range(4):
        weight=1-j/4;l[j]=np.rint(nborder*weight+l[j]*(1-weight)).astype('u1')
    land=unorient(l,ne)
    # Both neighbouring atlases store pixels at centres, not identical
    # corner coordinates. Preserve the baked base priority at the one
    # shared colour pixel; keep the other edge exact elsewhere.
    orient(land,base_edge)[0]=base_border
    for edge,border in earlier_land.items():assert np.array_equal(orient(land,edge)[0],border),'new surface modifies verified neighbor'
    nd=np.abs(orient(land,ne)[0].astype(int)-nborder.astype(int))
    neq=np.all(nd==0,axis=1)
    assert neq.sum()>=len(nborder)-1
    Image.fromarray(land).save(dest/'surface/fields.png',compress_level=4)
    x0,z0,x1,z1=rect
    overview=np.array(Image.fromarray(land).resize((x1-x0,z1-z0),Image.Resampling.BILINEAR))
    overview[field[:,:,1]>=128]=[88,91,97];overview[field[:,:,2]>=128]=[170,167,150];overview[field[:,:,0]>=230]=[57,125,155]
    Image.fromarray(overview).save(dest/'surface/overview.png',compress_level=4)
    sm['files']={p.name:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted((dest/'surface').glob('*.png'))}
    sm['neighbors']=prior_s+[{'patch':neighbor.name,'rect':nr,'seamSide':ne,'surfaceManifestSHA256':sha(nsraw),'generatedOldOverlapPixels':int(equal.size),'exactOverlapPixels':int(equal.sum()),'overlapMatchPercent':round(100*equal.mean(),4),'overlapChannelMaxDelta':delta.max(axis=(0,1)).tolist(),'newInteriorMaxDelta':int(interior_delta.max()),'crossings':pairs,'exactLandBoundaryPixels':int(neq.sum()),'landBoundaryPixels':len(nborder),'sharedCornerColorMaxDelta':int(nd.max())}]
    (dest/'surface/manifest.json').write_text(json.dumps(sm,indent=2)+'\n')
    print('ADJACENT HEIGHT',hm['neighbors'],'SURFACE',sm['neighbors'])
    return hm,sm
def run(source,world_source,world,dest,rect,neighbor):
    base_run(source,world_source,world,dest,rect)
    neighbors=neighbor if isinstance(neighbor,(list,tuple)) else [neighbor]
    assert neighbors
    for other in neighbors:hm,sm=add_neighbor(source,world_source,world,dest,rect,other)
    return hm,sm
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--world-source',required=True);p.add_argument('--world',required=True);p.add_argument('--out',required=True);p.add_argument('--rect',required=True,nargs=4,type=int);p.add_argument('--neighbor',required=True,action='append');a=p.parse_args()
    run(a.source,a.world_source,a.world,a.out,tuple(a.rect),a.neighbor)
