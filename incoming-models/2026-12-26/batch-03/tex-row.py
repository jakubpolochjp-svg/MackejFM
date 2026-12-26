from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np
rng=np.random.default_rng(20261226);N=512
def noise(n):return np.array(Image.fromarray(rng.integers(10,245,(n,n),dtype=np.uint8)).resize((N,N),Image.Resampling.BICUBIC))/255-.5
n=noise(12)*8+noise(60)*7+noise(N)*4
rows={2985:([196,73,60],[178,66,54],[110,114,112]),2986:([179,85,66],[190,127,116],[105,76,58]),2987:([170,64,59],[185,183,48],[114,111,102]),2988:([151,149,137],[208,197,158],[177,119,108])}
for cp,(front,inner,plinth) in rows.items():
 p=Path('tex'+str(cp));p.mkdir(exist_ok=True)
 for nm,base in [('plaster',front),('front',front),('panel',[148,152,150]),('inner',inner),('neutral',[180,177,170]),('plinth',plinth),('trim',[201,194,183]),('portal',[146,121,81]),('gable',[174,169,160]),('roof',[72,74,73])]:
  f=2.2 if cp==2988 and nm=='front' else 1.0
  img=np.uint8(np.clip(np.array(base)+n[:,:,None]*f,0,255));Image.fromarray(img).save(p/(nm+'.png'))
