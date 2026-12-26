from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np
rng=np.random.default_rng(20261226);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*7+noise(N)*4
p=Path('tex3019');p.mkdir(exist_ok=True)
for nm,base in [('plaster',[218,211,169]),('neutral',[180,177,170]),('plinth',[106,86,74]),('trim',[155,139,112]),('portal',[146,121,81]),('green',[113,159,147]),('roof',[101,101,98])]:
 Image.fromarray(np.uint8(np.clip(np.array(base)+n[:,:,None],0,255))).save(p/(nm+'.png'))
im=Image.new('RGB',(N,N),(180,158,127));d=ImageDraw.Draw(im)
for y in range(0,N,28):
 v=int(rng.integers(-7,8));d.rectangle((0,y,N,y+27),fill=(181+v,161+v,133+v));d.line((0,y,N,y),fill=(132+v,117+v,95+v),width=1)
im.save(p/'woodface.png')
