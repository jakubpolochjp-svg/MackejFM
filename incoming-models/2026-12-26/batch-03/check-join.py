import bpy,json,os,glob
from mathutils import Vector
out=[]
for p in json.load(open('join-rays-2985-2988.json')):
 errs=[]
 for check in p['checks']:
  bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.gltf(filepath=os.path.abspath(glob.glob((str(check['cp']))+'/*.glb')[0]));bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
  for x,y,z,nx,ny,nz,d in check['rays']:
   a=Vector((x,y,z));r=Vector((nx,ny,nz));ok,b,*_=bpy.context.scene.ray_cast(deps,a,r,distance=.65);assert ok,(p,check['cp'],a,r);errs.append(abs((b-a).length-d))
 out.append({'a':p['a'],'b':p['b'],'shared':p['shared'],'checks':len(errs),'max_error':max(errs)});assert max(errs)<.002,out[-1]
json.dump(out,open('joins-blender-2985-2988.json','w'),indent=2);print(out)
