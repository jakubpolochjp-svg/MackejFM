"""Generate transverse comparison sections from the four registered public
CAD wall plan fills. No changes to the game or real construction plans."""
from pathlib import Path
import numpy as np,json,struct
root=Path(__file__).resolve().parents[1]
j=json.loads((root/'tools/rubik58_wall_design.json').read_text())
c=np.array([538.,295.]);d=np.array([.932,-.363]);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
walls={r['id']:np.stack([(np.array(r['trianglesXZ'])-c)@d,(np.array(r['trianglesXZ'])-c)@n],axis=-1) for r in j['walls'] if r['id']!='detached_unclassified'}
def on_section(tris,s):
    vals=[]
    for t in tris:
        for i in range(3):
            a,b=t[i],t[(i+1)%3]
            if min(a[0],b[0])<=s<=max(a[0],b[0]) and abs(a[0]-b[0])>1e-8:
                vals.append(float(a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0])))
    return vals
def paths(p):
    b=p.read_bytes();i=0
    while i<len(b):
        k=struct.unpack_from('<I',b,i)[0];i+=4
        yield np.frombuffer(b,dtype='<f4',count=3*k,offset=i).reshape(-1,3)
        i+=k*12
lower=np.concatenate(list(paths(root/'world/rubik55_traffic.fm'))[:4])
rows=[]
for s in list(range(-120,-24,5))+list(range(25,121,5)):
    a,b=('R2','R3') if s<0 else ('R1','R4')
    left,right=on_section(walls[a],s),on_section(walls[b],s)
    if not left or not right:continue
    e0,e1=max(left),min(right)
    p=c+d*s+n*(e0+e1)*.5
    k=np.linalg.norm(lower[:,[0,2]]-p,axis=1).argmin()
    rows.append({'station':s,'walls':[a,b],'centerXZ':p.tolist(),'normalXZ':n.tolist(),'cadLeftXZ':(c+d*s+n*e0).tolist(),'cadRightXZ':(c+d*s+n*e1).tolist(),'cadPlanGapM':e1-e0,'expectedLowerY':float(lower[k,1])})
out={'source':'Public C201-2 2018 design cyan wall-repair plan envelope; comparison only. Wall width and face at road level can differ from this plan projection; actual engineering dimensions not inferred.','sections':rows}
(root/'tools/rubik58_wall_sections.json').write_text(json.dumps(out,indent=2)+'\n')
print('sections',len(rows),'plan gap range',min(r['cadPlanGapM'] for r in rows),max(r['cadPlanGapM'] for r in rows))
