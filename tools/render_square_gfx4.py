"""Offline geometry comparison, not a game screenshot. Run with Blender -b -t 4 -P ... -- <preview-dir> <output-dir>."""
import bpy,sys,json,pathlib,math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];src,out=map(pathlib.Path,args[:2]);out.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(info):
 m=bpy.data.materials.new('Game material');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.9;bs.inputs['Specular IOR Level'].default_value=.18
 bs.inputs['Base Color'].default_value=(*info['color'],1)
 bs.inputs['Alpha'].default_value=info.get('opacity',1)
 prev=None
 if info['vertexColors']:
  a=n.new('ShaderNodeVertexColor');a.layer_name='GameColor';prev=a.outputs['Color']
 if info['texture']:
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str((src/info['texture']).resolve()),check_existing=True)
  if info.get('alphaTest',0)>0:
   l.new(t.outputs['Alpha'],bs.inputs['Alpha'])
  if prev:
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;l.new(prev,mix.inputs[1]);l.new(t.outputs['Color'],mix.inputs[2]);prev=mix.outputs[0]
  else:
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[1].default_value=(*info['color'],1);l.new(t.outputs['Color'],mix.inputs[2]);prev=mix.outputs[0]
 if prev:l.new(prev,bs.inputs['Base Color'])
 return m
def load(name):
 objs=[]
 for k,item in enumerate(json.load(open(src/(name+'.json')))):
  p=item['verts'];verts=[(p[i]-1165,-(p[i+2]-1120),p[i+1]-40) for i in range(0,len(p),3)]
  idx=item['index'] if item['index'] is not None else list(range(len(verts)));faces=[idx[i:i+3] for i in range(0,len(idx),3)]
  mesh=bpy.data.meshes.new(name+str(k));mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(item['name'] or name+str(k),mesh);bpy.context.collection.objects.link(o);objs.append(o)
  for info in item['materials']:mesh.materials.append(mat(info))
  if item['name'].startswith('Tree crown'):
   for poly in mesh.polygons:poly.use_smooth=True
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
# Use the actual 128px game granite tile when provided. The terrain is still only a sampled preview.
if (src/'granite.png').exists():
 for o in terrain:
  for mat0 in o.data.materials:
   for n in mat0.node_tree.nodes:
    if n.type=='TEX_IMAGE':n.image=bpy.data.images.load(str((src/'granite.png').resolve()),check_existing=True)
  for uv in o.data.uv_layers.active.data:
   uv.uv *= 2.4/3.84

scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=810;scene.render.resolution_percentage=100
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.51,.65,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65
scene.view_settings.view_transform='AgX'
bpy.ops.object.light_add(type='SUN',location=(0,15,20));sun=bpy.context.object;sun.rotation_euler=(math.radians(-34),math.radians(-22),math.radians(-15));sun.data.energy=2.2;sun.data.angle=math.radians(12)

scene.cycles.samples=32;scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=810
# Presentation light for comparison, not a claim about game lighting.
sun.rotation_euler=(math.radians(42),math.radians(-26),math.radians(-15));sun.data.energy=2.75;sun.data.color=(1,.84,.65);sun.data.angle=math.radians(5)
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.48,.61,.8,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.5
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam
views={
 'castlefull':((-156,38,172),(-156,54,10),31),
 'plazawide':((25,42,19),(-90,64,10),30),
 'plaza':((20,40,7),(-75,40,10),27),
 'aerialall':((40,10,140),(-70,44,5),30),
 'castle':((-35,30,8),(-130,58,14),34),
 'whole':((-47,-110,175),(-44,40,4),32),
 'newrow':((-38,26,8),(-38,84,8),29),
 'detail':((-11,49,6.5),(-12,5,7.4),42),
 'angle':((-43,45,5.8),(-12,5,7.4),36),
 'front':((-16,125,14),(-16,0,7),42),
 'street':((-66,63,10),(-27,-2,7),38),
 'corner':((42,68,12),(-27,-3,7),36),
 'aerial':((-33,65,58),(-27,-3,4),38),
}
for spec in args[2:]:
 name,view=spec.split(':');loc,target,lens=views[view];cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 sun.data.energy=3.0*(1.16 if name=='after' else 1)
 sun.data.color=(1,.84*(.945 if name=='after' else 1),.65*(.83 if name=='after' else 1))
 scene.world.node_tree.nodes['Background'].inputs[1].default_value=.8*(.80 if name=='after' else 1)
 objs=load(name);scene.render.filepath=str((out/(name+'-'+view+'.png')).resolve());bpy.ops.render.render(write_still=True)
 for o in objs:bpy.data.objects.remove(o,do_unlink=True)
