"""Directly port original legacy mkMagistrat public exterior, not a new guess."""
import argparse,pathlib,json,base64,hashlib,sys,zlib,struct
import numpy as np
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;project=a.project;world=project/'world';sys.path.insert(0,str(project/'tools'));import pack;pack.out=world
sha=lambda x:hashlib.sha256(x).hexdigest();data=json.load(open(r/'magistrat-capture.json'));assert len(data)==166 and sum(len(q['ix'])//3 for q in data)==4346
origin=np.array([1110,41,1070]);groups={};source_faces=0;map_count=0;alpha_count=0;max_mosaic_delta=0.;region=np.frombuffer(zlib.decompress((world/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
def ground(x,z):
 u,v=np.clip(x-40,0,2047.99),np.clip(z-30,0,2015.99);i,j=int(u),int(v);return float((region[j,i]*(1-u+i)+region[j,i+1]*(u-i))*(1-v+j)+(region[j+1,i]*(1-u+i)+region[j+1,i+1]*(u-i))*(v-j))
for i,j in enumerate(data):
 p=np.array(j['p'],dtype=np.float64).reshape(-1,3)-origin;n=np.asarray(j['n']).reshape(-1,3);uv=np.asarray(j['uv']).reshape(-1,2);ix=np.asarray(j['ix'],dtype=np.int32);assert ix.max()<len(p) and len(ix)%3==0;source_faces+=len(ix)//3;tex=base64.b64decode(j['map'].split(',',1)[1]) if j['map'] else b'';map_count+=bool(tex);alpha_count+=bool(j['transparent']);key=(tuple(j['color']),sha(tex) if tex else None,bool(j['transparent']),float(j['opacity']))
 # Three.js canvas texture is uploaded bottom-origin (flipY=true);
 # Godot's decoded PNG coordinates are top-origin.
 if tex:uv[:,1]=1.-uv[:,1]
 if i==165:
  # The source mosaic matches its public sidewalk plan. Fit only terrain
  # elevation to the already-existing Godot road/ground grid to avoid z-fight.
  for v in p:
   h=ground(v[0]+1110,v[2]+1070)+.07;max_mosaic_delta=max(max_mosaic_delta,abs(h-v[1]));v[1]=h
 # Source landing cap (mesh 68) lies wholly within the union of
 # podium 67 and first step 69, including exactly coplanar top faces.
 # Remove only this invisible embedded piece to eliminate z-fighting.
 if i==68:continue
 groups.setdefault(key,{'parts':[],'tex':tex})['parts'].append((p,n,uv,ix))
parts=[];meta=[]
for key,value in groups.items():
 color,texture,alpha,opacity=key;verts=[];indices=[];off=0
 for p,n,uv,ix in value['parts']:
  verts.append(np.column_stack([p,n,uv]));indices.append(ix+off);off+=len(p)
 q=np.concatenate(verts);uniq,inv=np.unique(q,axis=0,return_inverse=True);ix=inv[np.concatenate(indices)];parts.append((uniq[:,:3],uniq[:,3:6],np.broadcast_to(color,uniq[:,:3].shape),uniq[:,6:8],ix,value['tex']));meta.append({'faces':len(ix)//3,'vertexCount':len(uniq),'textured':bool(value['tex']),'transparent':alpha,'opacity':opacity,'textureSHA256':texture})
assert sum(m['faces'] for m in meta)==source_faces-12 and map_count==4 and alpha_count==1 and max_mosaic_delta<1.0;pack.write('magistrat_html_overlay.fm',parts)
# The exact historical model carries its own shallow stairs. Provide a smooth
# exterior-only walking support matching the visible steps without exposing
# or generating any interior. The existing detailed building wall still
# provides the original collision boundary at the front of the building.
A=np.array([1342.9,1076.8]);B=np.array([1328.3,1095.8]);d=(B-A)/np.linalg.norm(B-A);out=np.array([-d[1],d[0]]);center=(A+B)*.5
# The upper landing height is the source step/podium measured top.
landing=max(data[68]['p'][1::3])-41.;width=4.2;outside=4.2;inner=2.62;door=.9
lo=ground(*(center+out*outside))+.03;assert .5<landing-lo<1.5
# Exact source stair width/range, collision ramp allowed for controller stair negotiation.
def vertex(u,o,y):
 q=center+d*u+out*o;return [q[0]-1110,y,q[1]-1070]
verts=[vertex(-width/2,outside,lo),vertex(width/2,outside,lo),vertex(width/2,inner,landing),vertex(-width/2,inner,landing),vertex(width/2,door,landing),vertex(-width/2,door,landing)]
faces=np.asarray([verts[i] for i in [0,1,2,0,2,3,3,2,4,3,4,5]],dtype='<f4');(world/'magistrat_steps_collision.fm').write_bytes(faces.tobytes())
report={'schema':1,'legacyHTMLSHA256':sha((r/'Frydek-Mistek.html').read_bytes()),'source':'direct actual Three.js scene extraction of original mkMagistrat() overlay, public exterior only; no interior or operation','sourceGroups':len(data),'sourceTriangles':source_faces,'runtimeTriangles':source_faces-12,'removedEmbeddedCoplanarTriangles':12,'runtimeSurfaces':len(parts),'textures':map_count,'transparentSignSurfaces':alpha_count,'overlaySHA256':sha((world/'magistrat_html_overlay.fm').read_bytes()),'materials':meta,'mosaicTerrainFitMaxM':max_mosaic_delta,'sourceSteps':{'heightM':landing-lo,'widthM':width,'runM':outside-inner,'bottom':vertex(0,outside,lo),'landing':vertex(0,inner,landing),'doorSide':vertex(0,door,landing),'collisionSHA256':sha(faces.tobytes())},'publicExteriorReferences':['https://www.visitfm.cz/cz/subjekt/magistrat-mesta-frydku-mistku','https://www.irozhlas.cz/zpravy-domov/ve-frydku-mistku-se-rozpadla-koalice-zastupitele-odvolali-z-vedeni-mesta_2403131702_mst','https://www.frydekmistek.cz/wp-content/uploads/2025/11/fm-11-2025-web.pdf#page=26']}
(project/'tools/magistrat_html_qa.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');(world/'magistrat_html_meta.fm').write_text(json.dumps({'schema':1,'materials':meta,'runtimeTriangles':source_faces-12,'overlaySHA256':report['overlaySHA256'],'steps':report['sourceSteps']},separators=(',',':')));print('source',len(data),'meshes',source_faces,'faces','runtime',len(parts),'surfaces','textures',map_count,'transparent',alpha_count,'mosaic adjustment',max_mosaic_delta,'step rise',landing-lo)
