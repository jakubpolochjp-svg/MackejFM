"""Generate an experimental south extension height patch from existing data.

No runtime changes. Exact baked north seam is retained, independently packed
2m tiles share their last row/column and can later stream one chunk at a time.
The 10m source is bilinearly interpolated; do not describe as 2m surveyed data.
"""
import argparse, base64, hashlib, json, zlib
from pathlib import Path
import numpy as np
from coverage_audit import in_rect, line_metrics

OLD=(40,-738,6440,3102)
PATCH=(5160,3102,6184,3870)
STEP=2
TW=128
TD=96
FADE=40.

def sha(data):
    return hashlib.sha256(data).hexdigest()

def sample_grid(grid, source_box, cell, rect):
    x=np.arange(rect[0],rect[2]+STEP,STEP,dtype=np.float64)
    z=np.arange(rect[1],rect[3]+STEP,STEP,dtype=np.float64)
    u=(x-source_box[0])/cell
    v=(z-source_box[1])/cell
    assert u.min()>=0 and v.min()>=0 and u.max()<grid.shape[1]-1 and v.max()<grid.shape[0]-1
    xi=u.astype(int);zi=v.astype(int)
    xn=u-xi;zn=v-zi
    a=grid[zi[:,None],xi[None,:]]*(1-xn)+grid[zi[:,None],xi[None,:]+1]*xn
    b=grid[zi[:,None]+1,xi[None,:]]*(1-xn)+grid[zi[:,None]+1,xi[None,:]+1]*xn
    return (a*(1-zn[:,None])+b*zn[:,None]).astype('<f4')

def blend_north(samples, seam, fade=FADE):
    assert samples.shape[1]==len(seam)
    correction=seam-samples[0]
    weight=np.maximum(0.,1-np.arange(len(samples))*STEP/fade).astype('<f4')
    result=samples+weight[:,None]*correction[None,:]
    result[0]=seam
    assert np.array_equal(result[0],seam)
    return result.astype('<f4')

def make_tiles(samples,outdir,rect):
    outdir.mkdir(parents=True,exist_ok=True)
    tiles=[]
    w=TW//STEP
    d=TD//STEP
    tx=(rect[2]-rect[0])//TW
    tz=(rect[3]-rect[1])//TD
    assert samples.shape==(tz*d+1,tx*w+1)
    for z in range(tz):
        for x in range(tx):
            tile=samples[z*d:z*d+d+1,x*w:x*w+w+1]
            raw=tile.astype('<f4').tobytes()
            packed=zlib.compress(raw,6)
            name=f'height_{x:02}_{z:02}.fm'
            (outdir/name).write_bytes(packed)
            tiles.append({'file':name,'x':rect[0]+x*TW,'z':rect[1]+z*TD,'samples':[w+1,d+1],'sha256':sha(packed),'rawSHA256':sha(raw),'bytes':len(packed)})
    return tiles

def verify_tiles(directory,tiles,grid,rect):
    w=TW//STEP
    d=TD//STEP
    seen={}
    for t in tiles:
        packed=(directory/t['file']).read_bytes()
        assert sha(packed)==t['sha256']
        raw=zlib.decompress(packed)
        assert sha(raw)==t['rawSHA256']
        a=np.frombuffer(raw,'<f4').reshape(d+1,w+1)
        x=(t['x']-rect[0])//TW
        z=(t['z']-rect[1])//TD
        assert np.array_equal(a,grid[z*d:z*d+d+1,x*w:x*w+w+1])
        seen[x,z]=a
    edges=0
    for (x,z),a in seen.items():
        if (x+1,z) in seen:
            assert np.array_equal(a[:,-1],seen[x+1,z][:,0]);edges+=1
        if (x,z+1) in seen:
            assert np.array_equal(a[-1,:],seen[x,z+1][0,:]);edges+=1
    return edges

def run(source,baked,dest):
    raw=Path(source).read_bytes()
    text=raw.decode()
    data=json.loads(json.loads(text.split('JSON.parse(')[1].split(');')[0]))
    alt=np.frombuffer(base64.b64decode(data['h']),'<i2').reshape(data['gr'],data['gc']).astype('<f4')*.01-41
    old_raw=zlib.decompress(Path(baked).read_bytes())
    old=np.frombuffer(old_raw,'<f4').reshape((OLD[3]-OLD[1])//STEP+1,(OLD[2]-OLD[0])//STEP+1)
    rect=PATCH
    assert rect[1]==OLD[3] and OLD[0]<=rect[0]<rect[2]<=OLD[2]
    off=(rect[0]-OLD[0])//STEP
    seam=old[-1,off:off+(rect[2]-rect[0])//STEP+1]
    samples=sample_grid(alt,data['box'],data['cell'],rect)
    correction=float(np.max(np.abs(samples[0]-seam)))
    samples=blend_north(samples,seam)
    assert np.isfinite(samples).all()
    tiles=make_tiles(samples,Path(dest),rect)
    edges=verify_tiles(Path(dest),tiles,samples,rect)
    assert np.array_equal(samples[0],seam)
    centers=np.array([np.array(row[0]).reshape(-1,2).mean(axis=0)/10. for row in data['b'] if len(row[0])>=6])
    count=int(in_rect(centers,rect).sum())
    road_stats=line_metrics([np.array(r[4],dtype=float) for r in data['r']],rect)
    road_stats['patchKm']=road_stats.pop('currentKm')
    manifest={'status':'experimental_height_data_only_no_runtime_import','sourceSHA256':sha(raw),'bakedRawSHA256':sha(old_raw),'rect':rect,'sampleSpacingM':STEP,'originalSourceSpacingM':data['cell'],'tileSizeM':[TW,TD],'tileCount':len(tiles),'exactSharedTileEdges':edges,'exactOldNorthSamples':len(seam),'northCorrectionMaxM':correction,'fadeM':FADE,'heightMinM':float(samples.min()),'heightMaxM':float(samples.max()),'adjacentHeightDeltaMaxM':float(max(np.abs(np.diff(samples,axis=0)).max(),np.abs(np.diff(samples,axis=1)).max())),'potentialFootprintCentroids':count,'sourceRoadLines':road_stats,'tiles':tiles}
    (Path(dest)/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k!='tiles'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('baked')
    p.add_argument('destination')
    a=p.parse_args()
    run(a.source,a.baked,a.destination)
