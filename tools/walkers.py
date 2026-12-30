"""Preserve original skin weights, bind poses and two animation clips for the 24 civilian variants."""
from traffic import *
from scipy.spatial import cKDTree
def models():
 people=json.loads(json.loads((src/'people.js').read_text().split('JSON.parse(')[1].split(');')[0]))
 cast=json.loads((src/'batch-rig-civilians.js').read_text().split('batchRig=')[1].strip(';\n '))['models']
 data={k:people[k] for k in ['names','tracks','parent']}
 data['cast']=[]
 for body in ['male','female']:
  rest=people['skel'][body]
  info={'rest':rest['rest'],'inv':arr(rest['ibm']).reshape(-1,16).tolist()}
  for action in ['walk','idle']:
   clip=people['clips'][body][action]
   count=clip['nf']
   r=arr(clip['r'],'<i2').reshape(count,-1,4)/32767.
   p=arr(clip['p'],'<i2').reshape(count,-1)/10000.
   info[action]=[np.vstack([np.r_[v,0],f]).round(6).tolist() for v,f in zip(p,r)]
  data[body]=info
 for key,m in cast.items():
  g=m['mesh']
  p=arr(g['p'],'<i2').reshape(-1,3)*.0001
  n=arr(g['n'],'i1').reshape(-1,3)/127.
  uv=arr(g['uv'],'<u2').reshape(-1,2)/65535.
  ix=arr(g['i'],'<u4' if g.get('i32') else '<u2')
  tex=base64.b64decode(m['tex'].split(',')[1])
  write(key+'.fm',[(p,n,[1]*3,uv,ix,tex)])
  joints=arr(g['j'],'u1')
  w=arr(g['w'],'u1')
  assert len(w)==len(p)*4==len(joints) and joints.max()<len(data['names'])
  (out/(key+'_skin.fm')).write_bytes(joints.tobytes()+w.tobytes())
  data['cast'].append([key,m['body']])
 (out/'rig.fm').write_text(json.dumps(data,separators=(',',':')))
 print('Rigs',len(cast),len(data['names']),'bones')
def footpaths():
 bank=np.array(Image.open(out/'roads.fm'))[:,:,0]
 blocks=[Polygon(poly[0],poly[1:]).buffer(0) for _,_,poly,*_ in world['buildings']]+[Polygon(pairs(r[0])).buffer(0) for r in O['b'] if len(r[0])>5]
 tree=shapely.STRtree(blocks)
 obstacles=load(out/'nature.fm')
 trees=cKDTree(np.array([r[:2] for r in obstacles[1]+obstacles[2]+load(out/'groves.fm')]))
 paths=[]
 for row in world['roads']+O['r']:
  if row[1] not in ('path','footway','pedestrian') or row[2] or row[8] or row[9] in ('private','no') or row[14]=='crossing' or len(row[4])<2:continue
  l=LineString(row[4])
  if l.length<21 or not l.intersects(shapely.box(40,-738,6440,3102)):continue
  xy=shapely.get_coordinates(shapely.line_interpolate_point(l,np.arange(1,l.length-1,1.)))
  x,z=xy.T
  good=(x>50)&(z> -728)&(x<6430)&(z<3092)
  good&=bank[np.clip((z+738).astype(int),0,3839),np.clip((x-40).astype(int),0,6399)]==0
  good&=trees.query(xy)[0]>.82
  good&=np.hypot(x-obstacles[0][0],z-obstacles[0][1])>4.5
  idx=tree.query(shapely.points(xy),predicate='dwithin',distance=.65)[0]
  good[idx]=False
  y=heights(x,z)
  good[1:]&=np.abs(np.diff(y))<.24
  for start,end in np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2):
   if end-start>=16:paths.append(np.column_stack([x[start:end]-1110,y[start:end]+.025,z[start:end]-1070]))
 store('footpaths',paths)
 print('Paths',len(paths),'metres',sum(map(len,paths)),'nearest',sorted(round(np.linalg.norm(p[:,[0,2]],axis=1).min()) for p in paths)[:7])
if __name__=='__main__':models();footpaths()
