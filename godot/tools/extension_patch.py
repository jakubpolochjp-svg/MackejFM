"""Generate one contiguous rectangular extension on any edge of the baked city.
Source 10 m terrain is interpolated to 2 m. Exactly match the baked seam,
retain a bounded fade, and audit the old surface overlap before any import.
"""
import argparse,base64,json,zlib,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from patch_height import OLD,STEP,TW,TD,FADE,sample_grid,blend_north,make_tiles,verify_tiles
from patch_surface import render,runs,HALO
from coverage_audit import in_rect,line_metrics
def sha(data):return hashlib.sha256(data).hexdigest()
def side(rect,old=OLD):
    x0,z0,x1,z1=rect;ox,oz,ex,ez=old
    if x1==ox and oz<=z0<z1<=ez:return 'east'
    if x0==ex and oz<=z0<z1<=ez:return 'west'
    if z1==oz and ox<=x0<x1<=ex:return 'south'
    if z0==ez and ox<=x0<x1<=ex:return 'north'
    raise ValueError('rectangle must share exactly one contiguous base edge')
def orient(a,edge):
    # Seam is row zero; increasing first axis points away from base.
    if edge=='north':return a
    if edge=='south':return a[::-1]
    if edge=='west':return np.swapaxes(a,0,1)
    if edge=='east':return np.swapaxes(a,0,1)[::-1]
    raise ValueError(edge)
def unorient(a,edge):
    if edge=='north':return a
    if edge=='south':return a[::-1]
    if edge=='west':return np.swapaxes(a,0,1)
    if edge=='east':return np.swapaxes(a[::-1],0,1)
    raise ValueError(edge)
def baked_seam(a,rect,edge,spacing,inclusive,old_bounds=OLD):
    x0,z0,x1,z1=rect;ox,oz,ex,ez=old_bounds
    extra=1 if inclusive else 0
    if edge in ['north','south']:
        start=(x0-ox)//spacing;end=(x1-ox)//spacing+extra
        return a[-1 if edge=='north' else 0,start:end]
    start=(z0-oz)//spacing;end=(z1-oz)//spacing+extra
    return a[start:end,-1 if edge=='west' else 0]
def expand_overlap(rect,edge):
    x0,z0,x1,z1=rect
    return {'north':(x0,z0-HALO,x1,z1),'south':(x0,z0,x1,z1+HALO),'west':(x0-HALO,z0,x1,z1),'east':(x0,z0,x1+HALO,z1)}[edge]
def old_overlap(a,rect,edge,old_bounds=OLD):
    x0,z0,x1,z1=rect;ox,oz,ex,ez=old_bounds
    if edge in ('north','south'):
        start=x0-ox;end=x1-ox
        p=a[-HALO:,start:end] if edge=='north' else a[:HALO,start:end]
    else:
        start=z0-oz;end=z1-oz
        p=a[start:end,-HALO:] if edge=='west' else a[start:end,:HALO]
    # The expanded new raster orientation reads from inside old to new.
    return orient(p,edge)
def height_bundle(data,raw,baked,rect,edge,dest):
    old_raw=zlib.decompress(Path(baked).read_bytes())
    old=np.frombuffer(old_raw,'<f4').reshape((OLD[3]-OLD[1])//STEP+1,(OLD[2]-OLD[0])//STEP+1)
    alt=np.frombuffer(base64.b64decode(data['h']),'<i2').reshape(data['gr'],data['gc']).astype('<f4')*.01-41
    samples=sample_grid(alt,data['box'],data['cell'],rect)
    seam=baked_seam(old,rect,edge,STEP,True)
    arr=orient(samples,edge)
    correction=float(np.max(np.abs(arr[0]-seam)))
    result=unorient(blend_north(arr,seam),edge)
    assert np.array_equal(orient(result,edge)[0],seam)
    assert np.isfinite(result).all()
    tiles=make_tiles(result,Path(dest),rect)
    edges=verify_tiles(Path(dest),tiles,result,rect)
    centers=np.array([np.array(row[0]).reshape(-1,2).mean(axis=0)/10. for row in data['b'] if len(row[0])>=6])
    count=int(in_rect(centers,rect).sum())
    road_stats=line_metrics([np.array(r[4],dtype=float) for r in data['r']],rect);road_stats['patchKm']=road_stats.pop('currentKm')
    m={'status':'experimental_height_data_only_no_runtime_import','sourceSHA256':sha(raw),'bakedRawSHA256':sha(old_raw),'rect':rect,'seamSide':edge,'sampleSpacingM':STEP,'originalSourceSpacingM':data['cell'],'tileSizeM':[TW,TD],'tileCount':len(tiles),'exactSharedTileEdges':edges,'exactOldSeamSamples':len(seam),'seamCorrectionMaxM':correction,'fadeM':FADE,'heightMinM':float(result.min()),'heightMaxM':float(result.max()),'adjacentHeightDeltaMaxM':float(max(np.abs(np.diff(result,axis=0)).max(),np.abs(np.diff(result,axis=1)).max())),'potentialFootprintCentroids':count,'sourceRoadLines':road_stats,'tiles':tiles}
    (Path(dest)/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps({k:v for k,v in m.items() if k!='tiles'},indent=2))
    return m
def surface_bundle(data,raw,world_raw,fields,roads,rect,edge,dest):
    x0,z0,x1,z1=rect
    # The existing outer raster combines the public outer and inner
    # source roads/water. Reproduce the same union near the seam.
    inner=json.loads(json.loads(world_raw.decode().split('JSON.parse(')[1].split(');')[0]))
    merged=dict(data)
    merged['r']=data['r']+inner['roads']
    merged['w']=data['w']+[(np.asarray(row,dtype=float)*10).reshape(-1).tolist() for row in inner['water']]
    base,field=render(merged,expand_overlap(rect,edge))
    f=orient(field,edge);l=orient(base,edge)
    old_road=np.asarray(Image.open(roads).convert('RGB'))
    overlap=old_overlap(old_road,rect,edge)
    assert overlap.shape==f[:HALO].shape
    equal=np.all(overlap==f[:HALO],axis=2)
    delta=np.abs(overlap.astype(int)-f[:HALO].astype(int)).max(axis=(0,1))
    field_new=unorient(f[HALO:],edge)
    land_new=np.array(Image.fromarray(unorient(l[HALO:],edge)).resize(((x1-x0)//2,(z1-z0)//2),Image.Resampling.LANCZOS))
    old_field=np.asarray(Image.open(fields).convert('RGB'))
    old_border=baked_seam(old_field,rect,edge,2,False)
    land=orient(land_new,edge)
    first_delta=np.abs(land[0].astype(int)-old_border.astype(int))
    for j in range(4):
        weight=1-j/4;land[j]=np.rint(old_border*weight+land[j]*(1-weight)).astype('u1')
    assert np.array_equal(land[0],old_border)
    land_new=unorient(land,edge)
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    Image.fromarray(field_new).save(dest/'roads.png',compress_level=4)
    Image.fromarray(land_new).save(dest/'fields.png',compress_level=4)
    overview=np.array(Image.fromarray(land_new).resize((x1-x0,z1-z0),Image.Resampling.BILINEAR))
    overview[field_new[:,:,1]>=128]=[88,91,97]
    overview[field_new[:,:,2]>=128]=[170,167,150]
    overview[field_new[:,:,0]>=230]=[57,125,155]
    Image.fromarray(overview).save(dest/'overview.png',compress_level=4)
    # Pair crossings across adjacent one-metre pixel centres. Offset
    # crossing boundaries can produce one-pixel differences, retained.
    before=overlap[-1];after=f[HALO]
    road_before=before[:,1]>=128;road_after=after[:,1]>=128
    water_before=before[:,0]>=230;water_after=after[:,0]>=230
    walk_before=before[:,2]>=128;walk_after=after[:,2]>=128
    m={'status':'surface_data_only_no_runtime_import','rect':rect,'seamSide':edge,'sourceSHA256':sha(raw),'worldSourceSHA256':sha(world_raw),'generatedOldOverlapPixels':int(equal.size),'exactOverlapPixels':int(equal.sum()),'overlapMatchPercent':round(100*equal.mean(),4),'overlapChannelMaxDelta':delta.tolist(),'exactLandBoundaryPixels':len(old_border),'landColorDeltaBeforeFadeMax':int(first_delta.max()),'landFadeM':8,
    'roadSeamSegmentsOld':runs(road_before),'roadSeamSegmentsNew':runs(road_after),'roadSeamSegmentsPaired':runs(road_before&road_after),'waterSeamSegmentsOld':runs(water_before),'waterSeamSegmentsNew':runs(water_after),'waterSeamSegmentsPaired':runs(water_before&water_after),'walkSeamSegmentsOld':runs(walk_before),'walkSeamSegmentsNew':runs(walk_after),'walkSeamSegmentsPaired':runs(walk_before&walk_after),
    'roadPixels':int((field_new[:,:,1]>=128).sum()),'walkPixels':int((field_new[:,:,2]>=128).sum()),'waterPixels':int((field_new[:,:,0]>=230).sum()),'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(dest.glob('*.png'))}}
    (dest/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps(m,indent=2))
    return m
def run(source,world_source,world,dest,rect):
    edge=side(rect);assert all((v-OLD[i%2])%STEP==0 for i,v in enumerate(rect))
    assert (rect[2]-rect[0])%TW==0 and (rect[3]-rect[1])%TD==0
    raw=Path(source).read_bytes();data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    world=Path(world);dest=Path(dest)
    return height_bundle(data,raw,world/'outer.fm',rect,edge,dest/'height'),surface_bundle(data,raw,Path(world_source).read_bytes(),world/'fields.fm',world/'roads.fm',rect,edge,dest/'surface')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--world-source',required=True);p.add_argument('--world',required=True);p.add_argument('--out',required=True);p.add_argument('--rect',required=True,nargs=4,type=int);a=p.parse_args();run(a.source,a.world_source,a.world,a.out,tuple(a.rect))
