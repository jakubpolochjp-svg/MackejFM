"""Public C201-2 registered blue vector rails beside western end-wall areas.
Differentiate exterior upper railing (within coping) and lower road
guardrail (outside wall). Reconcile only missing game spans to exact
original visible rail start endpoints; no new city zones or raw drawings.
"""
from pathlib import Path
import numpy as np,json,fitz,argparse,hashlib
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('pdf',type=Path);args=a.parse_args()
m=np.array(json.loads((P/'tools/rubik49_user_evidence.json').read_text())['orthoGrid']['gameToEPSG5514']);fit=np.array(json.loads((P/'tools/rubik58_wall_design.json').read_text())['C201_2']['pdfToEPSG5514'])
o=np.array([538.,295.]);d=np.array([.932,-.363]);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
def game(p):en=np.array([p.x,p.y,1])@fit;return (en-m[2])@np.linalg.inv(m[:2])
ds=fitz.open(args.pdf)[0].get_drawings()
# Original game rail starts were independently extracted from actual visible
# surfaces9 and11. The source endpoints are fixed, not a fictional extension.
spec=[
 ('R2','upper',[7310,7316,7322,7328],-166.07,-150.487,2.745,-22.238),
 ('R3','upper',[9934,9940,9946,9952,9958,9964,9970],-164.85,-139.177,18.171,-22.219),
 ('R2','lower',list(range(7032,7038)),-166.07,-151.587,3.615,-23.16),
 ('R3','lower',list(range(7111,7118)),-164.85,-140.466,17.629,-23.16),
]
rows=[]
for bank,kind,seq,start,end,nend,top in spec:
 data=[]
 for obj in ds:
  if obj['seqno'] not in seq:continue
  assert tuple(round(x,2) for x in obj['color'])==(0.,.25,1.)
  for it in obj['items']:
   if it[0]!='l':continue
   a,b=game(it[1]),game(it[2])
   if np.linalg.norm(b-a)<.7:continue # tiny perpendicular tick marks not rail centerline
   for p in (a,b):
    data.append(((p-o)@d,(p-o)@n))
 data=np.array(data);data=data[np.argsort(data[:,0])]
 s=np.unique(data[:,0]);v=np.array([np.median(data[np.abs(data[:,0]-x)<1e-8,1]) for x in s])
 assert start>=s[0]-.03 and end<=s[-1]+.03
 # Explicit connection over <=2.5m to actual existing rail. The original upper
 # axis can differ by nearly a metre from 2018 design; preserve safe continuity.
 pts=[]
 for x in np.linspace(start,end,round((end-start)/.25)+1):
  cad=float(np.interp(x,s,v))
  b=max(0.,1.-(end-x)/(2.5 if kind=='upper' else 1.0));b=b*b*(3-2*b)
  # Extrapolate the fixed endpoint along the nearby design tangent and blend
  # its lateral difference, rather than turning a long straight rail abruptly.
  shift=nend-float(np.interp(end,s,v))
  nn=cad+b*shift
  p=o+d*x+n*nn
  pts.append({'s':float(x),'n':nn,'xz':p.tolist(),'cadN':cad,'blend':b})
 rows.append({'wall':bank,'kind':kind,'vectorSeqs':seq,'startS':start,'endS':end,'joinN':nend,'joinTopY':top,'maxLateralAdaptM':abs(nend-float(np.interp(end,s,v))),'rows':pts})
out={'source':'Public C201-2 road guardrail and upper rail vector families, registered to existing source. Prior source rendered endpoints deliberately preserved. Design geometry adapted within 2.5m upper/1m lower, not as-built.','sourceSHA256':hashlib.sha256(args.pdf.read_bytes()).hexdigest(),'originXZ':o.tolist(),'axis':d.tolist(),'normal':n.tolist(),'rails':rows}
(P/'tools/rubik67_west_rail_design.json').write_text(json.dumps(out,indent=2)+'\n')
for r in rows:print(r['wall'],r['kind'],len(r['rows']),round(r['maxLateralAdaptM'],3),r['rows'][-1]['n'])
