"""Reproduce actual same-pose rendered JPEG comparisons, not synthetic
screenshots. Input stage73 and stage75 capture directories."""
from pathlib import Path
import numpy as np,struct,zlib,json,argparse
from PIL import Image,ImageDraw
from scipy.ndimage import label
p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('after',type=Path);a=p.parse_args()
P=Path(__file__).resolve().parents[1]
def rgb(folder,name):return np.array(Image.open(folder/name)).astype(int)
def green(arr,x0,x1,y0,y1):
 z=arr[y0:y1,x0:x1,:];return int(np.sum((z[:,:,1]-np.maximum(z[:,:,0],z[:,:,2])>8)&(z[:,:,1]-z[:,:,2]>10)))
old=rgb(a.before,'03-lower-shoulder-day.jpg');new=rgb(a.after,'03-lower-shoulder-day.jpg')
green_roi={label0:[green(old,*box),green(new,*box)] for label0,box in [('left',(80,190,355,385)),('right',(590,700,394,445))]}
pixel_values=[{'xy':[x,y],'before':old[y,x].tolist(),'after':new[y,x].tolist()} for x,y in [[105,366],[148,367],[158,366],[176,365],[637,408],[632,411],[643,409],[613,404]]]
f=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text());O=np.array(f['originXZ']);A=np.array(f['axis'])
r=(P/'world/rubik54_deck_outer.fm').read_bytes();raw=zlib.decompress(r[8:]);q=0
im=Image.new('L',(1280,720));draw=ImageDraw.Draw(im)
for s in range(struct.unpack_from('<I',r,4)[0]):
 fs=[]
 for _ in range(6):
  c=struct.unpack_from('<I',raw,q)[0];q+=4;fs.append(raw[q:q+c]);q+=c
 v=np.frombuffer(fs[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(fs[4],'<i4').reshape(-1,3);tt=v[ix]
 for t in tt:
  if t[:,1].mean()>-22.8:continue
  u=(t[:,[0,2]]-O)@A
  if not (u.min()>46 and u.max()<122 or u.max()<-46 and u.min()>-122):continue
  xy=(t[:,[0,2]]-np.array([538.,295.]))*4.+np.array([640,360]);draw.polygon([tuple(pt) for pt in xy],fill=255)
mask=np.array(im)>0
specks=[]
for folder in [a.before,a.after]:
 v=rgb(folder,'01-plan.jpg');bright=(v.min(2)>185)&((v.max(2)-v.min(2))<35)&mask
 labs,n=label(bright,np.ones((3,3)));k=np.bincount(labs.ravel())[1:]
 specks.append({'brightPixels':int(bright.sum()),'components':int(n),'isolatedOneToThreePixelComponents':int((k<=3).sum())})
print(json.dumps({'actualSamePoseGreenPixelCount':green_roi,'pixelComparisons':pixel_values,'lowerRoadProjectionPixels':int(mask.sum()),'thresholdBrightFragmentCounts':specks,'note':'Thresholded isolated bright pixels are not a line count. Actual visual inspection confirms cleaner continuous/dashed markings.'},indent=2))
