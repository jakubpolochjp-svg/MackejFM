"""Combine the 22 headless bus leg shape-audit records with source road masks.
Run audit_all_bus_legs.gd per 309/310 first, saving BUS_LEG_TRACE as line-309.json
and line-310.json in the selected results directory.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image


def run(world,tools,results,out):
    world,tools,results=map(Path,(world,tools,results))
    raw=(tools/'bus_routes_study.fm').read_bytes();doc=json.load(open(tools/'bus_routes_study.json',encoding='utf-8'));roads=(world/'roads.fm').read_bytes()
    im=np.asarray(Image.open(world/'roads.fm').convert('RGB'));assert hashlib.sha256(raw).hexdigest()==doc['routeSHA256'];off=0;all_rows=[]
    for line in doc['lines']:
        if 'samples' not in line:continue
        n=struct.unpack_from('<I',raw,off)[0];off+=4;p=np.frombuffer(raw,'<f4',count=2*n,offset=off).reshape(-1,2).astype(float);off+=8*n
        ix=np.arange(n);v=p[np.minimum(ix+3,n-1)]-p[np.maximum(ix-3,0)];v/=np.maximum(.05,np.linalg.norm(v,axis=1))[:,None];right=np.column_stack([-v[:,1],v[:,0]])
        bad=np.zeros(n,bool);water=np.zeros(n,bool)
        for fore in [-5.8,-3.,0.,3.,5.8]:
            for side in [-1.25,0.,1.25]:
                q=p+v*fore+right*side+[1070,1808]
                g=map_coordinates(im[:,:,1],[(q[:,1]-.5),(q[:,0]-.5)],order=1,mode='constant',cval=0)
                r=map_coordinates(im[:,:,0],[(q[:,1]-.5),(q[:,0]-.5)],order=1,mode='constant',cval=255)
                bad|=g<127;water|=r>127
        arc=np.diff(p,axis=0);d=np.linalg.norm(arc,axis=1);cross=np.abs(arc[:-1,0]*arc[1:,1]-arc[:-1,1]*arc[1:,0]);radius=np.divide(d[:-1]*d[1:]*np.linalg.norm(arc[:-1]+arc[1:],axis=1),2*cross,out=np.full_like(cross,1e9),where=cross>1e-8);radius=np.r_[radius[0],radius,radius[-1]]
        rows=json.load(open(results/('line-'+line['line']+'.json'),encoding='utf-8'));assert len(rows)==len(line['stops'])-1
        for i,row in enumerate(rows):
            a,b=line['stops'][i]['at'],line['stops'][i+1]['at']+1
            assert row['line']==line['line'] and row['leg']==i and row['samples']==b-a
            row.pop('trace',None)
            row.update(roadMaskOutside=int(bad[a:b].sum()),waterMask=int(water[a:b].sum()),tightBelow5=int((radius[a:b]<5).sum()),minRadiusM=float(radius[a:b].min()))
            row['passesStaticGates']=not any(row[k] for k in ['contacts','unsupported','roadMaskOutside','waterMask','tightBelow5']) and row['maxGradeSin']<=.12 and row['maxTurnDegPerSample']<=20
            row['status']='EXISTING_ACTIVE_PILOT' if (line['line'],i) in [('309',9),('310',1)] else ('CANDIDATE_NOT_ACTIVE' if row['passesStaticGates'] else 'HOLD_STATIC_GATE')
            all_rows.append(row)
    assert len(all_rows)==22 and off==len(raw)
    res={'schema':1,'engine':'Godot 4.7.2-stable ed1daf0bf headless','routeSHA256':doc['routeSHA256'],'roadsSHA256':hashlib.sha256(roads).hexdigest(),'notice':'Static 2.70 x 2.50 x 12.13 m shape queries per ~1 m archived road-derived sample, no NPC. Road mask at 15 footprint sample positions oriented from source +-3m; not a current timetable, service or visual clearance guarantee. Contacts are shape query samples, not collisions during live service. MaxGradeSin <= .12 and radius >=5m conservative gates.','totals':{'legs':len(all_rows),'distanceM':sum(x['length'] for x in all_rows),'staticShapeClearLegs':sum(x['contacts']==0 and x['unsupported']==0 for x in all_rows),'allStaticGatesLegs':sum(x['passesStaticGates'] for x in all_rows),'existingActive':2},'legs':all_rows}
    Path(out).write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(res['totals'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--world',required=True);p.add_argument('--tools',required=True);p.add_argument('--results',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.world,a.tools,a.results,a.out)
