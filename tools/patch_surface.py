"""Experimental south extension land-use and road/water fields from outer.js.
The legacy south seam is checked on an 8m overlap. Uses the same 1m pixel
centres, palette, corridor widths and analytic distances as streets.py.
No imagery or source road geometry is invented; not a runtime import.
"""
import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from patch_height import PATCH

PALETTE=dict(g='#87a457',k='#aaa99e',r='#b8b2a1',a='#b7ad76',f='#537338',p='#8da060',s='#89ae70',i='#a19d94',o='#819952',c='#76914f',h='#969d72',y='#b2a994')
WIDTH_RAW=dict(primary=8,primary_link=5,secondary=7,secondary_link=5,tertiary=6,tertiary_link=5,residential=5,living_street=4,unclassified=4,service=3,track=3,footway=2,path=1,cycleway=2,steps=1,pedestrian=3)
WIDTHS=dict(primary=8.2,primary_link=5.3,secondary=6.8,secondary_link=4.9,tertiary=6.1,tertiary_link=4.8,residential=5.1,living_street=4.2,unclassified=4.5,service=3.15,track=2.7,footway=1.65,path=1.15,cycleway=2.45,steps=1.6,pedestrian=3.1)
WALK=('footway','path','pedestrian','steps','cycleway')
HALO=8

def source_pairs(row):
    return np.array(row,dtype=float).reshape(-1,2)/10.

def render(data,rect):
    x0,z0,x1,z1=rect
    width,height=x1-x0,z1-z0
    base=Image.new('RGB',(width,height),'#99ab72')
    mask=Image.new('L',base.size)
    land=ImageDraw.Draw(base);pen=ImageDraw.Draw(mask)
    def px(points):return [(round(x-x0),round(z-z0)) for x,z in points]
    for k,row in data['a']:
        if k not in PALETTE:continue
        land.polygon(px(source_pairs(row)),PALETTE[k])
    for row in data['w']:pen.polygon(px(source_pairs(row)),255)
    for w,row in data['l']:pen.line(px(source_pairs(row)),255,width=max(1,round(w)))
    for r in sorted(data['r'],key=lambda r:WIDTH_RAW.get(r[1],0)):
        _,kind,bridge,surface,line,w,lanes=r[:7]
        if kind not in WIDTH_RAW:continue
        w=w or (max(3,min(18,lanes*3)) if lanes else WIDTH_RAW[kind])
        pen.line(px(line),90 if kind in WALK else 165,width=max(1,round(w)),joint='curve')
    raw=np.array(mask)
    field=np.zeros((height,width,3),dtype='u1')
    field[:,:,0]=(raw==255)*255
    def paint(x,z,u,v,r,k):
        x=x-x0-.5;z=z-z0-.5;u=u-x0-.5;v=v-z0-.5
        margin=r+1.6
        left=max(0,int(min(x,u)-margin));top=max(0,int(min(z,v)-margin))
        right=min(width,math.ceil(max(x,u)+margin));bottom=min(height,math.ceil(max(z,v)+margin))
        if left>=right or top>=bottom:return
        dx=u-x;dz=v-z
        if abs(dx)+abs(dz)<.001:return
        xx=np.arange(left,right,dtype='f')-x
        zz=np.arange(top,bottom,dtype='f')[:,None]-z
        t=np.clip((xx*dx+zz*dz)/(dx*dx+dz*dz),0,1)
        dist=r-np.hypot(xx-t*dx,zz-t*dz)
        values=np.clip(127.5+dist*92.,0,255).astype('u1')
        slab=field[top:bottom,left:right,k]
        np.maximum(slab,values,out=slab)
    for row in data['r']:
        _,kind,_,_,line,w,lanes=row[:7]
        if kind not in WIDTHS:continue
        w=w or (max(2.65,min(18,lanes*(2.7 if kind=='service' else 3.05))) if lanes and kind not in WALK else WIDTHS[kind])
        for (x,z),(u,v) in zip(line,line[1:]):paint(x,z,u,v,max(.68,w*.5),2 if kind in WALK else 1)
    return np.asarray(base),field

def runs(arr):
    return int(np.count_nonzero(arr & ~np.r_[False,arr[:-1]]))

def run(source,old_fields,old_roads,dest):
    raw=Path(source).read_bytes()
    text=raw.decode()
    data=json.loads(json.loads(text.split('JSON.parse(')[1].split(');')[0]))
    x0,z0,x1,z1=PATCH
    base,field=render(data,(x0,z0-HALO,x1,z1))
    # Legacy road raster coordinates x=40:z=-738. Compare generated overlap,
    # do not modify any existing pixels; if different, block runtime import.
    road_old=np.asarray(Image.open(old_roads).convert('RGB'))
    off=x0-40
    old_overlap=road_old[-HALO:,off:off+x1-x0]
    assert old_overlap.shape==field[:HALO].shape
    equal=np.all(old_overlap==field[:HALO],axis=2)
    field_new=field[HALO:]
    # Land colour atlas is 2m sampled. Match the old edge with an 8m fade.
    land_new=np.array(Image.fromarray(base[HALO:]).resize(((x1-x0)//2,(z1-z0)//2),Image.Resampling.LANCZOS))
    fields_old=np.asarray(Image.open(old_fields).convert('RGB'))
    old_border=fields_old[-1,off//2:(off+x1-x0)//2]
    first_delta=np.abs(land_new[0].astype(int)-old_border.astype(int))
    for j in range(4):
        weight=1-j/4
        land_new[j]=np.rint(old_border*weight+land_new[j]*(1-weight)).astype('u1')
    assert np.array_equal(land_new[0],old_border)
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    Image.fromarray(field_new).save(dest/'roads.png',compress_level=4)
    Image.fromarray(land_new).save(dest/'fields.png',compress_level=4)
    before=old_overlap[-1,:,1]>=128
    after=field_new[0,:,1]>=128
    water_before=old_overlap[-1,:,0]>=230
    water_after=field_new[0,:,0]>=230
    overview=np.array(Image.fromarray(land_new).resize((x1-x0,z1-z0),Image.Resampling.BILINEAR))
    overview[field_new[:,:,1]>=128]=[88,91,97]
    overview[field_new[:,:,2]>=128]=[170,167,150]
    overview[field_new[:,:,0]>=230]=[57,125,155]
    Image.fromarray(overview).save(dest/'overview.png',compress_level=4)
    result={'status':'surface_data_only_no_runtime_import','rect':PATCH,'sourceSHA256':hashlib.sha256(raw).hexdigest(),
      'generatedOldOverlapPixels':int(equal.size),'exactOverlapPixels':int(equal.sum()),'overlapMatchPercent':round(100*equal.mean(),4),
      'overlapChannelMaxDelta':np.abs(old_overlap.astype(int)-field[:HALO].astype(int)).max(axis=(0,1)).tolist(),
      'exactLandBoundaryPixels':len(old_border),'landColorDeltaBeforeFadeMax':int(first_delta.max()),'landFadeM':8,
      'roadNorthSegmentsOld':runs(before),'roadNorthSegmentsNew':runs(after),'roadNorthSegmentsPaired':runs(before&after),
      'waterNorthSegmentsOld':runs(water_before),'waterNorthSegmentsNew':runs(water_after),'waterNorthSegmentsPaired':runs(water_before&water_after),
      'roadPixels':int((field_new[:,:,1]>=128).sum()),'walkPixels':int((field_new[:,:,2]>=128).sum()),'waterPixels':int((field_new[:,:,0]>=230).sum()),
      'files':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.glob('*.png'))}}
    (dest/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source');p.add_argument('old_fields');p.add_argument('old_roads');p.add_argument('dest')
    a=p.parse_args();run(a.source,a.old_fields,a.old_roads,a.dest)
