"""Public C201-4.1..4.4 elevation working-joint marks, projected into the
existing registered C201-2 main wall envelopes. No original drawings embedded.
Only the 20mm specified exterior rubber-joint material is rendered, not structure.
"""
from pathlib import Path
import fitz,numpy as np,json,argparse,hashlib
P=Path(__file__).resolve().parents[1]
arg=argparse.ArgumentParser();arg.add_argument('folder',type=Path);args=arg.parse_args()
design=json.loads((P/'tools/rubik58_wall_design.json').read_text())
origin=np.array([538.,295.]);axis=np.array([.932,-.363]);axis/=np.linalg.norm(axis);normal=np.array([-axis[1],axis[0]])
bounds={r['id']:np.array(r['trianglesXZ']).reshape(-1,2)-origin for r in design['walls'] if r['id'].startswith('R')}
# Exact dimension line IDs/lengths and view direction from the full drawings.
# R2 depicts the same short working-joint marks black rather than red.
plans={1:(1627,107.302,False,None),2:(3022,105.744,False,[74,75,76,77,78,79,80,81,82,83,3006,3007,3011]),3:(2710,104.909,True,None),4:(199,105.365,True,None)}
rows=[]
for i,(seq,length,reverse,black) in plans.items():
 f=next(args.folder.glob(f'C201_4.{i}_*.pdf'));doc=fitz.open(f);page=doc[0];ds=page.get_drawings()
 dim=next(d['rect']*page.rotation_matrix for d in ds if d['seqno']==seq)
 assert abs(dim.width-length*72/2.54)<.3 and dim.height<.1
 pts=[]
 for d in ds:
  c=d.get('color');r=d['rect']*page.rotation_matrix
  if black is None:
   if not c or not (.90<c[0]<.95 and .1<c[1]<.14 and .12<c[2]<.16):continue
  elif d['seqno'] not in black:continue
  assert r.width<.2 and 25<r.height<26 and len(d['items'])==1,(i,d['seqno'],r)
  if dim.x0<r.x0<dim.x1:pts.append((r.x0,d['seqno']))
 pts.sort()
 b=bounds[f'R{i}'];t=b@axis;v=b@normal
 lo=float(t.min());hi=float(t.max())
 stations=[]
 for x,seq_id in pts:
  frac=(x-dim.x0)/dim.width
  s=hi-(hi-lo)*frac if reverse else lo+(hi-lo)*frac
  stations.append(dict(cadVector=seq_id,elevationDistanceM=frac*length,projectedStationM=s))
 assert len(stations)=={1:13,2:12,3:12,4:12}[i]
 rows.append(dict(wall=f'R{i}',documentSHA256=hashlib.sha256(f.read_bytes()).hexdigest(),drawingLengthM=length,projectedLengthM=hi-lo,drawingDimensionVector=seq,stationBoundsM=[lo,hi],normalBoundsM=[float(v.min()),float(v.max())],reverse=reverse,joints=stations))
out={'source':'Public G2218 11/2018 ZDS/PDPS C201-4.1–4.4 short working joint marks, linked to already registered C201-2 plan envelope by normalized projected dimension. The design specifies 20mm rubber-sealed joints. Not present-day as-built or exact surveyed spacing. Transition walls and soffits not assigned joints without evidence.',
 'widthM':.02,'axis':axis.tolist(),'originXZ':origin.tolist(),'walls':rows}
(P/'tools/rubik61_working_joints.json').write_text(json.dumps(out,indent=2)+'\n')
for r in rows:print(r['wall'],len(r['joints']),round(r['projectedLengthM']-r['drawingLengthM'],3),[round(x['projectedStationM'],3) for x in r['joints']])
