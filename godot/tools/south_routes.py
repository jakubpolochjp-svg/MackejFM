"""Diagnostic centerlines of actual public vehicle-route rows; no path-to-car conversion."""
import argparse,hashlib,json,math
from pathlib import Path
IDS=['44394713','292654080','233243590','219546399']
def sample(points):
    p=[tuple(v) for v in points];out=[];dist=0.;next_m=0.
    for a,b in zip(p,p[1:]):
        length=math.dist(a,b)
        if length<.001:continue
        while next_m<=dist+length:
            t=(next_m-dist)/length
            out.append([round(a[0]+(b[0]-a[0])*t-1110,4),round(a[1]+(b[1]-a[1])*t-1070,4)])
            next_m+=1
        dist+=length
    return out,dist
def run(src,dst):
    raw=Path(src).read_bytes()
    data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    rows={r[-1]:r for r in data['r']}
    routes=[]
    for id in IDS:
        r=rows[id]
        assert r[1] in ('residential','unclassified','service') and not r[8] and r[9] not in ('private','no') and r[13] not in ('yes','1','-1')
        p,length=sample(r[4])
        assert all(4055<=x<=5069 and 1800<z<=2795 for x,z in p)
        routes.append({'id':id,'class':r[1],'lengthM':round(length,3),'points':p})
    doc={'sourceSHA256':hashlib.sha256(raw).hexdigest(),'routes':routes}
    Path(dst).write_text(json.dumps(doc,separators=(',',':'))+'\n')
    print([(r['id'],r['lengthM']) for r in routes])
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--source',required=True);a.add_argument('--out',required=True);args=a.parse_args();run(args.source,args.out)
