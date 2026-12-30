"""Open the existing OSM roof object at Dobrá station without affecting the
other nine owners in its batched mesh. All attributes and roof faces remain.
The OSM version/tag proof is recorded separately from game geometry.
"""
import argparse,hashlib,json,struct,zlib
from pathlib import Path
import numpy as np
ID=321008766

def digest(x):return hashlib.sha256(x).hexdigest()
def run(source,original,evidence,output,manifest):
    raw=Path(source).read_bytes();doc=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    row=[r for r in doc['b'] if r[-1]==ID];assert len(row)==1
    corners=np.array(row[0][0]).reshape(-1,2)*.1-[1110.,1070.];assert corners.shape==(4,2)
    proof=json.loads(Path(evidence).read_text())
    if 'elements' in proof:
        obj=proof['elements'][0];assert obj['id']==ID and obj['type']=='way' and obj['tags']['building']=='roof'
        fact={'id':ID,'building':'roof','version':obj['version'],'timestamp':obj['timestamp'],'url':f'https://api.openstreetmap.org/api/0.6/way/{ID}.json'}
    else:
        fact=proof['osm'];assert fact['id']==ID and fact['building']=='roof'
    data=Path(original).read_bytes();length,count=struct.unpack_from('<II',data);rawmesh=zlib.decompress(data[8:]);assert count==1 and length==len(rawmesh)
    parts=[];pos=0
    for _ in range(6):
        n=struct.unpack_from('<I',rawmesh,pos)[0];pos+=4;parts.append(rawmesh[pos:pos+n]);pos+=n
    assert pos==len(rawmesh)
    vertices=np.frombuffer(parts[0],'<f4').reshape(-1,3)
    indices=np.frombuffer(parts[4],'<i4').reshape(-1,3)
    matched=np.linalg.norm(vertices[:,[0,2],None]-corners.T[None,:,:],axis=1).min(axis=1)<.035
    tri=vertices[indices]
    all_corners=matched[indices].all(axis=1)
    normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);horizontal=np.abs(normals[:,1])>1e-4
    roof=np.flatnonzero(all_corners & horizontal & (np.ptp(tri[:,:,1],axis=1)<1e-4))
    assert len(roof)==2,roof
    top=float(tri[roof[0],0,1]);assert np.max(np.abs(tri[roof,:,1]-top))<1e-4
    # Adjacent station and signal-box triangles share some corners but
    # differ in ceiling height. Do not select any of them.
    walls=np.flatnonzero(all_corners & ~horizontal & (np.abs(tri[:,:,1].max(axis=1)-top)<1e-4) & (np.ptp(tri[:,:,1],axis=1)>1.))
    assert len(walls)==8 and np.array_equal(walls,np.arange(roof[0]-8,roof[0])),(walls,roof)
    assert len(set(indices[walls].flatten()) & set(indices[~np.isin(np.arange(len(indices)),walls)].flatten()))==0
    corrected=np.delete(indices,walls,axis=0).astype('<i4')
    parts[4]=corrected.tobytes();newraw=b''.join(struct.pack('<I',len(p))+p for p in parts)
    result=struct.pack('<II',len(newraw),count)+zlib.compress(newraw,4)
    Path(output).write_bytes(result)
    report={'schema':1,'osm':fact,'sourceSHA256':digest(Path(source).read_bytes()),'originalMeshSHA256':digest(data),'correctedMeshSHA256':digest(result),'mesh':'suburb_61_28','sourceOwner':'OB.321008766','roofHeightM':top,'roofTrianglesRetained':roof.tolist(),'removedWallTriangles':walls.tolist(),'originalTriangleCount':len(indices),'correctedTriangleCount':len(corrected),'geometryNote':'Only eight vertical triangles of the tagged roof owner removed; all other triangles and vertex attributes retained. Existing roof has no inferred walls or posts.'}
    Path(manifest).write_text(json.dumps(report,indent=2)+'\n')
    print('PASS',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--original',required=True);p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);p.add_argument('--manifest',required=True);a=p.parse_args();run(a.source,a.original,a.evidence,a.output,a.manifest)
