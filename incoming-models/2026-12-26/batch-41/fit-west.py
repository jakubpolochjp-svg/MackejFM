import json,numpy as np
from pathlib import Path
cp=3528;p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;z=S[:,2];A=np.c_[uv,np.ones(len(uv))];R=np.array(d['ring'][:-1])
P=np.array(next(t for t in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if t['type']=='hip')['planes']);pred=(A@P.T).min(1);err=abs(pred-z)
raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='maxminmulti',groups=[len(P)])],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-np.array([0,0,B]),3).tolist(),np.quantile(err,[.5,.9,1]))
