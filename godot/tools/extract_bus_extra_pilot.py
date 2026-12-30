"""Reproduce the verified game-only extra 310 leg from archived study samples.
No change to the original study; one bounded road-mask correction in runtime copy.
"""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

SOURCE_SHA='911cc1b1ab90a1d935c64ab704dda5ad11a24957eb1bcfd2f4a20d1d0548353c'
PILOT_SHA='768b7a2b99d023243bb5a9bde89a4461ba39c2ffa53f31c303b8d3f067cbf73f'
FIRST,LAST,BUFFER=7602,8139,3
CORRECTION_CENTER,CORRECTION_RADIUS,CORRECTION_M=7866,8,-.45

def run(tools,world):
    tools,world=Path(tools),Path(world)
    raw=(tools/'bus_routes_study.fm').read_bytes();doc=json.load(open(tools/'bus_routes_study.json',encoding='utf-8'))
    assert hashlib.sha256(raw).hexdigest()==doc['routeSHA256']==SOURCE_SHA
    off=0
    for line in doc['lines']:
        if 'samples' not in line:continue
        n=struct.unpack_from('<I',raw,off)[0];off+=4;body=raw[off:off+n*8];off+=n*8
        if line['line']=='310':break
    assert line['line']=='310' and line['stops'][9]['at']==FIRST and line['stops'][10]['at']==LAST
    source=list(struct.iter_unpack('<ff',body));points=[];changed=0
    for i in range(FIRST-BUFFER,LAST+BUFFER+1):
        x,z=source[i];u=(i-CORRECTION_CENTER)/CORRECTION_RADIUS
        if abs(u)<1:
            a,b=source[i-3],source[i+3];dx,dz=b[0]-a[0],b[1]-a[1];norm=math.hypot(dx,dz)
            assert norm>.05
            bump=(1+math.cos(math.pi*u))/2*CORRECTION_M
            x-=dz/norm*bump;z+=dx/norm*bump;changed+=1
        points.append((x,z))
    payload=struct.pack('<I',len(points))+b''.join(struct.pack('<ff',*p) for p in points)
    assert changed==15 and hashlib.sha256(payload).hexdigest()==PILOT_SHA
    (world/'bus310_anenska_pilot.fm').write_bytes(payload)
    print(f'{len(points)} samples; {changed} adjusted; verified {PILOT_SHA}')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--tools',required=True);p.add_argument('--world',required=True);a=p.parse_args();run(a.tools,a.world)
