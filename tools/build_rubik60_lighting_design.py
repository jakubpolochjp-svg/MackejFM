"""Public SO401 D401-2 light-symbol roots only, transcribed from plan coordinate table.
No wiring, electrical details or original drawing are redistributed.
Coordinates are 2018 design, not an as-built survey. Candidate support gate is separate.
"""
from pathlib import Path
import json,numpy as np,struct
P=Path(__file__).resolve().parents[1]
# The red crossed circles at either side of every one of these twenty roots denote two heads.
# Other numbered plan points are not lamp symbols; deliberately omitted.
TABLE="""12 467003.118 1118954.670
13 466973.424 1118941.208
14 466943.718 1118929.154
15 466914.811 1118918.161
16 466883.278 1118907.484
17 466995.329 1118970.307
18 466965.799 1118957.447
19 466935.872 1118945.336
20 466908.668 1118935.078
21 466878.222 1118924.826
50 466836.888 1118893.492
51 466810.538 1118886.432
52 466779.397 1118878.774
53 466748.125 1118871.843
54 466715.775 1118866.125
56 466832.107 1118910.324
57 466806.275 1118903.537
58 466775.445 1118896.077
59 466743.205 1118889.477
60 466712.569 1118884.477"""
m=np.array(json.loads((P/'tools/rubik49_user_evidence.json').read_text())['orthoGrid']['gameToEPSG5514'])
old=np.array(list(struct.iter_unpack('<4f',(P/'world/rubik50_lights.fm').read_bytes())))
points={}
for row in TABLE.splitlines():
 i,y,x=row.split(); en=-np.array([float(y),float(x)])
 points[int(i)]=(en,(en-m[2])@np.linalg.inv(m[:2]))
groups=[[12,13,14,15,16],[17,18,19,20,21],[50,51,52,53,54],[56,57,58,59,60]]
records=[]
for bank,ids in enumerate(groups,1):
 for j,i in enumerate(ids):
  en,pos=points[i]
  tangent=points[ids[min(j+1,4)]][1]-points[ids[max(j-1,0)]][1]
  heading=np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
  d=np.linalg.norm(old[:,:2]-pos,axis=1); ix=int(d.argmin())
  records.append(dict(id=i,bank=bank,epsg5514=en.tolist(),xz=pos.tolist(),heading=heading.tolist(),
   heads=2,heightM=12.,armM=2.5,nearestIllustrativeLampIndex=ix,nearestIllustrativeLampDistanceM=float(d[ix])))
out=dict(source='Public P19V00000006 item 9, SO401 D401-1 / D401-2 11/2018, design not verified as-built. Only visible exterior lamp roots. Physical support not yet proven.',
 designMastCount=20,designHeadCount=40,records=records)
(P/'tools/rubik60_lighting_design.json').write_text(json.dumps(out,indent=2)+'\n')
