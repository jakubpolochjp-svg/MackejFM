"""Project the OSM square polygon using the existing project's geographic
extent and axis convention. No imagery or fabricated facade data.
"""
import argparse,hashlib,json
from pathlib import Path

def run(world,osm,output):
    raw=Path(world).read_bytes();w=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]));bounds=w['bounds']
    items=json.loads(Path(osm).read_text())['elements'];obj=next(x for x in items if x['type']=='way' and x['id']==26582889);assert obj['tags']['place']=='square' and obj['tags']['surface']=='sett'
    ns={x['id']:x for x in items if x['type']=='node'};assert obj['nodes'][0]==obj['nodes'][-1]
    sx=w['width']/(bounds[2]-bounds[0]);sz=w['depth']/(bounds[3]-bounds[1])
    ring=[[round((ns[n]['lon']-bounds[0])*sx-1110,2),round((bounds[3]-ns[n]['lat'])*sz-1070,2)] for n in obj['nodes'][:-1]]
    report={'schema':1,'source':{'id':obj['id'],'version':obj['version'],'timestamp':obj['timestamp'],'place':'square','surface':'sett','url':'https://api.openstreetmap.org/api/0.6/way/26582889/full.json','worldSHA256':hashlib.sha256(raw).hexdigest()},'polygon':ring,'pedestrianStart':[-451.0,1147.0],'carStart':[-518.28,1077.34],'carSourceRow':'26582894','carYaw':-0.3373}
    Path(output).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('square',len(ring),'vertices',report['source'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--world',required=True);p.add_argument('--osm',required=True);p.add_argument('--output',required=True);a=p.parse_args();run(a.world,a.osm,a.output)
