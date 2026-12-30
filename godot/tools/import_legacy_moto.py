"""Decode the user's original HTML quantized motorcycle meshes exactly."""
import argparse,pathlib,json,sys,hashlib,base64
import numpy as np
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--moto-js',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--rider-capture',type=pathlib.Path);a=ap.parse_args();p=a.project;w=p/'world';sys.path.insert(0,str(p/'tools'));import pack;pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest();raw=a.moto_js.read_bytes();data=json.loads(raw.decode().split('=',1)[1].rstrip(';\n '));meta=data['meta'];parts=[]
for key in ['body','fork','fwheel','rwheel','head','tail']:
 q=data['g'][key]
 pos=np.frombuffer(base64.b64decode(q['p']),'<i2').reshape(-1,3).astype(float)*.001
 normals=np.frombuffer(base64.b64decode(q['n']),'i1').reshape(-1,3).astype(float)/127
 color=(np.frombuffer(base64.b64decode(q['c']),'u1').reshape(-1,3).astype(float)/255)**2.2
 ix=np.frombuffer(base64.b64decode(q['i']),'<u4' if q.get('i32') else '<u2').astype(np.int32)
 assert len(pos)==len(normals)==len(color) and ix.max()<len(pos)
 # Original quantized motorcycle triangles are almost uniformly wound
 # against authored outward normals; correct winding before shared
 # packer's Three CCW to Godot CW conversion. No vertex or face changes.
 tri=ix.reshape(-1,3)
 face=np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]])
 dot=(face*normals[tri[:,0]]).sum(axis=1)
 source_outward=float(np.mean(dot>0))
 assert source_outward<.01
 ix=tri[:,::-1].copy().reshape(-1)
 material={'roughness':.46,'metallic':.5,'emission':None}
 if key=='head':material={'roughness':.3,'metallic':0.,'emission':'fff0b0','emissionIntensity':.11};color=np.broadcast_to(np.array([1.,.9047,.624]),color.shape)
 if key=='tail':material={'roughness':.4,'metallic':0.,'emission':'ff1a1a','emissionIntensity':.3};color=np.broadcast_to(np.array([.1946,.00518,.00518]),color.shape)
 ident='legacy_moto_'+key;pack.write(ident+'.fm',[(pos,normals,color,np.zeros((len(pos),2)),ix,b'')])
 parts.append(dict(id=ident,sourcePart=key,faces=len(ix)//3,vertices=len(pos),sha256=sha((w/(ident+'.fm')).read_bytes()),material=material,sourceOutwardWindingFraction=source_outward,windingCorrected=True,bounds=[pos.min(0).tolist(),pos.max(0).tolist()]))
if a.rider_capture:
 rider=json.loads(a.rider_capture.read_text())
 pos=np.asarray(rider['pos'],float).reshape(-1,3)
 normals=np.asarray(rider['normals'],float).reshape(-1,3)
 uv=np.asarray(rider['uv'],float).reshape(-1,2)
 ix=np.asarray(rider['ix'],np.int32)
 tex=base64.b64decode(rider['tex'].split(',',1)[1])
 assert len(pos)==len(normals)==len(uv) and ix.max()<len(pos) and np.isfinite(normals).all()
 assert np.min(np.linalg.norm(normals,axis=1))>.9
 ident='legacy_moto_rider'
 pack.write(ident+'.fm',[(pos,normals,np.ones((len(pos),3)),uv,ix,tex)])
 parts.append(dict(id=ident,sourcePart='rider',faces=len(ix)//3,vertices=len(pos),sha256=sha((w/(ident+'.fm')).read_bytes()),material={'roughness':.83,'metallic':0.,'emission':None},bounds=[pos.min(0).tolist(),pos.max(0).tolist()],sourceVariant=rider['variant'],pose=rider['pose'],originalPlacement=rider['metadata'],sourceTextureSHA256=sha(tex),sourceInputs=rider['sources'],captureSHA256=sha(a.rider_capture.read_bytes())))
report=dict(schema=1,sourceSHA256=sha(raw),source='original user HTML fm-data/moto.js; quantized source positions, normals, face vertex sets and vertex colors; six inverted triangle windings corrected',metadata=meta,parts=parts)
(w/'legacy_moto_meta.fm').write_text(json.dumps(report,separators=(',',':')))
(p/'tools/legacy_moto_qa.json').write_text(json.dumps(report,indent=2))
print('original model',sum(q['faces'] for q in parts),'faces',sum(q['vertices'] for q in parts),'vertices',meta)
