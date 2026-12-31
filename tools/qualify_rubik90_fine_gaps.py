import json,numpy as np,collections,hashlib
from pathlib import Path
import argparse
a=argparse.ArgumentParser();a.add_argument('--probe-dir',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();p=args.probe_dir
rows=json.load(open(p/'exact-shoulder-before-complete.json'))
out=[];failed=[]
for r in rows:
 s=r['samples'];cands=[]
 for i,a in enumerate(s):
  if a[5] not in ('RubikOriginalSupport10','RubikHeldAsphaltSupport') or a[2] is None or a[4]<.90:continue
  if a[0]<-.30 or a[0]>.25:continue
  for j in range(i+1,min(len(s),i+19)):
   b=s[j]
   if b[5]!='@StaticBody3D@4466' or b[2] is None or b[4]<.90:continue
   if any(x[5] in ('RubikOriginalSupport10','RubikHeldAsphaltSupport','@StaticBody3D@4466') and x[2] is not None and abs(x[2]-a[2])<.3 for x in s[i+1:j]):continue
   width=b[0]-a[0];dy=abs(b[2]-a[2])
   depth=max([0]+[(a[2]+(x[0]-a[0])/width*(b[2]-a[2])-(x[2] if x[2] is not None else -100)) for x in s[i+1:j]])
   if dy<.25 and width<=.8:cands.append((i,j,width,dy,depth))
   else:failed.append([r['s'],r['side'],i,j,width,dy,depth])
   break
 if cands:
  i,j,w,dy,depth=min(cands,key=lambda x:x[2])
  out.append({**r,'gaps':[{'innerSupported':s[i],'outerSupported':s[j],'dropM':depth,'maxWidthM':w}],'isOpen':depth>.15})
print('all bracket rows',len(out),'open',sum(r['isOpen'] for r in out),'closed',sum(not r['isOpen'] for r in out),'fail',len(failed))
for side in [-1,1]:
 a=[r['s'] for r in out if r['side']==side and r['isOpen']];blocks=np.split(np.array(a),np.where(np.diff(a)>.26)[0]+1)
 print('open',side,[(b[0],b[-1],len(b)) for b in blocks if len(b)])
 a=[r['s'] for r in out if r['side']==side];blocks=np.split(np.array(a),np.where(np.diff(a)>.26)[0]+1)
 print('all',side,[(b[0],b[-1],len(b)) for b in blocks if len(b)])
# For an open section, include a real measured closed support bracket only
# one station adjacent, allowing exact source clipping to taper and avoiding
# the mathematical end-line pinhole. Never join arbitrary closed stretches.
openkeys={(r['s'],r['side']) for r in out if r['isOpen']}
use=[r for r in out if r['isOpen'] or (r['s']-.25,r['side']) in openkeys or (r['s']+.25,r['side']) in openkeys]
# Keep original actual measured 0.5m brackets where dense exact shoulder scan
# has no bracket, or original 10cm sampling proved gap missed by edge scan.
legacy=json.load(open(p/'dense-gap-qualified2.json'));d={(r['s'],r['side']):r for r in use}
missingold=[]
for r in legacy:
 k=(r['s'],r['side'])
 if k not in d:
  missingold.append(k);d[k]={**r,'isOpen':True,'legacyBracket':True}
print('old missing',len(missingold),missingold[:15])
use=list(d.values());use.sort(key=lambda r:(r['side'],r['s']))
qualified=[{k:r[k] for k in ['s','side','edge','baseY','gaps','isOpen'] if k in r} for r in use]
data={'source':'Precise physical shoulder outer edge independently measured from exact existing original support collision mesh; real stage90a raycast at 5cm transverse and 25cm longitudinal spacing. Open gap must have two actual supported source edges; closed endpoint only immediately adjacent to actual open gap. Supplemental legacy verified brackets retained where exact shoulder scan has no bracket. All source triangles preserved.','baseCandidate':'71e5efcf120a63d583c270e539b755d11da643ba','allRows':len(rows),'raysPerRow':41,'openRows':sum(r['isOpen'] for r in use),'qualifiedRows':len(qualified),'closedEndpointRows':sum(not r['isOpen'] for r in use),'supplementalLegacyRows':len(missingold),'rawProbeSHA256':hashlib.sha256((p/'exact-shoulder-before-complete.json').read_bytes()).hexdigest(),'qualified':qualified}
args.output.write_text(json.dumps(data,separators=(',',':'))+'\n')
print('final use',len(qualified),'open',data['openRows'],'closed',data['closedEndpointRows'])
