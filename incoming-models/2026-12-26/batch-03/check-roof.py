import bpy,json,os,glob
from mathutils import Vector
D=json.load(open('roof-rays-2985-2988.json'));result={}
for cp in [2985,2986,2987,2988]:
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.gltf(filepath=os.path.abspath(glob.glob((str(cp))+'/*.glb')[0]));bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();Z=[]
 for i,pair in enumerate(D):
  vv=[x for x in pair if x['cp']==cp]
  if not vv:continue
  v=vv[0];x,y=v['xy'];ok,b,*_=bpy.context.scene.ray_cast(deps,Vector((x,y,40)),Vector((0,0,-1)),distance=60);assert ok
  z=b.z+v['base'];Z.append(dict(i=i,z=z,fit=v['fit'],err=abs(z-v['fit'])))
 result[cp]=Z
assert all(x['err']<.015 for p in result.values()for x in p),result
out=[]
for a,b in [(2985,2986),(2986,2987),(2987,2988)]:
 A={z['i']:z for z in result[a]};B={z['i']:z for z in result[b]};d=[abs(A[i]['z']-B[i]['z']) for i in A.keys()&B.keys()];assert len(d)==16;out.append(dict(a=a,b=b,pairs=len(d),minRoofDifference=min(d),maxRoofDifference=max(d)))
print(out);json.dump(dict(seams=out,each=result),open('roof-joins-2985-2988.json','w'),indent=2)
