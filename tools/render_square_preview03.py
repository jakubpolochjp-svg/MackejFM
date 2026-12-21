"""Offline geometry comparison, not a game screenshot. Run with Blender -b -t 4 -P ... -- <preview-dir> <output-dir>."""
import bpy,sys,json,pathlib,math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];src,out=map(pathlib.Path,args[:2]);out.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(info):
 m=bpy.data.materials.new('Game material');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.9;bs.inputs['Specular IOR Level'].default_value=.18
 bs.inputs['Base Color'].default_value=(*info['color'],1)
 prev=None
 if info['vertexColors']:
  a=n.new('ShaderNodeVertexColor');a.layer_name='GameColor';prev=a.outputs['Color']
 if info['texture']:
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str((src/info['texture']).resolve()),check_existing=True)
  if prev:
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;l.new(prev,mix.inputs[1]);l.new(t.outputs['Color'],mix.inputs[2]);prev=mix.outputs[0]
  else:prev=t.outputs['Color']
 if prev:l.new(prev,bs.inputs['Base Color'])
 return m
def load(name):
 objs=[]
 for k,item in enumerate(json.load(open(src/(name+'.json')))):
  p=item['verts'];verts=[(p[i]-1165,-(p[i+2]-1120),p[i+1]-40) for i in range(0,len(p),3)]
  idx=item['index'] if item['index'] is not None else list(range(len(verts)));faces=[idx[i:i+3] for i in range(0,len(idx),3)]
  mesh=bpy.data.meshes.new(name+str(k));mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(item['name'] or name+str(k),mesh);bpy.context.collection.objects.link(o);objs.append(o)
  for info in item['materials']:mesh.materials.append(mat(info))
  for g in item['groups']:
   for j in range(g['start']//3,(g['start']+g['count'])//3):mesh.polygons[j].material_index=g['materialIndex']
  if item['uv']:
   uv=mesh.uv_layers.new(name='UVMap')
   for poly in mesh.polygons:
    flip=item['materials'][poly.material_index]['flipY']
    for i in poly.loop_indices:
     v=mesh.loops[i].vertex_index;u,w=item['uv'][v*2:v*2+2];uv.data[i].uv=(u,w if flip else 1-w)
  if item['color']:
   attr=mesh.color_attributes.new(name='GameColor',type='FLOAT_COLOR',domain='POINT');c=item['color'];attr.data.foreach_set('color',[q for i in range(0,len(c),3) for q in (*c[i:i+3],1)])
 return objs
terrain=load('terrain')
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.51,.65,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65
scene.view_settings.view_transform='AgX'
bpy.ops.object.light_add(type='SUN',location=(0,15,20));sun=bpy.context.object;sun.rotation_euler=(math.radians(-34),math.radians(-22),math.radians(-15));sun.data.energy=2.2;sun.data.angle=math.radians(12)
bpy.ops.object.camera_add(location=(-10,88,11));cam=bpy.context.object;target=Vector((-8,-3,6.2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=42;scene.camera=cam
for name in (args[2:] or ['before','after','far']):
 objs=load(name);scene.render.filepath=str((out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)
 for o in objs:bpy.data.objects.remove(o,do_unlink=True)
