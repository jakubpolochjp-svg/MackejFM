"""Freeze independently checked 309/310 game-pilot legs apart from later
experimental full-line studies. Both preserve the exact source samples."""
import argparse,hashlib,json,struct
from pathlib import Path
SELECT={'309':(9,10,7400,7899,'Frýdlantská','Ostravská'),'310':(1,2,501,1001,'Ostravská','Frýdlantská')}
def run(tools,world):
 tools,world=Path(tools),Path(world);p=(tools/'bus_routes_study.fm').read_bytes();d=json.load(open(tools/'bus_routes_study.json'));sha=hashlib.sha256(p).hexdigest();assert sha==d['routeSHA256']
 off=0;found=set()
 for line in d['lines']:
  if 'samples' not in line:continue
  n=struct.unpack_from('<I',p,off)[0];off+=4;body=p[off:off+n*8];off+=n*8
  key=line['line']
  if key not in SELECT:continue
  i,j,first,last,frm,to=SELECT[key];a,b=line['stops'][i],line['stops'][j];assert a['at']==first and b['at']==last
  buf=3;data=body[(a['at']-buf)*8:(b['at']+buf+1)*8];payload=struct.pack('<I',len(data)//8)+data
  (world/f'bus{key}_pilot.fm').write_bytes(payload)
  report={'schema':1,'line':key,'from':frm,'to':to,'first':a['at'],'last':b['at'],'buffer':buf,'samples':len(data)//8,'sourceStudySHA256':sha,'pilotSHA256':hashlib.sha256(payload).hexdigest(),'sourceTrip':line['trip'],'notice':'Verified single game pilot leg, not a full live MHD line or current timetable.'}
  (world/f'bus{key}_pilot.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(report);found.add(key)
 assert found==set(SELECT),found
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--tools',required=True);p.add_argument('--world',required=True);a=p.parse_args();run(a.tools,a.world)
