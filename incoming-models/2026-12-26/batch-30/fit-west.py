import json,numpy as np
from pathlib import Path
for cp in [2688,2693,2710]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
 pre=json.load(open(p/'roof-preliminary-candidates.json'))['models'];m=next(t for t in pre if t['type']==('mono' if cp in (2688,2693) else 'gableY'));P=np.array(m['planes']);err=np.abs((A@P.T).min(1)-z)
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='maxminmulti',groups=[len(P)])],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.quantile(err,.9),max(err))
