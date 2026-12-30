"""Freeze the already verified 309 Frýdlantská–Ostravská leg, independently
of later experimental full-line study modifications."""
import argparse,hashlib,json,struct
from pathlib import Path

def run(tools,world):
 tools,world=Path(tools),Path(world);p=(tools/'bus_routes_study.fm').read_bytes();d=json.load(open(tools/'bus_routes_study.json'));sha=hashlib.sha256(p).hexdigest();assert sha==d['routeSHA256']
 off=0
 for line in d['lines']:
  if 'samples' not in line:continue
  n=struct.unpack_from('<I',p,off)[0];off+=4;body=p[off:off+n*8];off+=n*8
  if line['line']!='309':continue
  a,b=line['stops'][9],line['stops'][10];assert a['at']==7400 and b['at']==7899
  buf=3;data=body[(a['at']-buf)*8:(b['at']+buf+1)*8];payload=struct.pack('<I',len(data)//8)+data
  (world/'bus309_pilot.fm').write_bytes(payload)
  report={'schema':1,'line':'309','from':'Frýdlantská','to':'Ostravská','first':a['at'],'last':b['at'],'buffer':buf,'samples':len(data)//8,'sourceStudySHA256':sha,'pilotSHA256':hashlib.sha256(payload).hexdigest(),'sourceTrip':line['trip'],'notice':'Verified single game pilot leg, not a full live MHD line or current timetable.'}
  (world/'bus309_pilot.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(report);return
 raise RuntimeError('missing 309')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--tools',required=True);p.add_argument('--world',required=True);a=p.parse_args();run(a.tools,a.world)
