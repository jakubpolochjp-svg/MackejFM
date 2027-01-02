extends SceneTree
func _init():call_deferred("run")
func digest(b):
 var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(b);return ctx.finish().hex_encode()
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false)
 var models=JSON.parse_string(FileAccess.get_file_as_string("res://tools/post660-import-qa.json"))
 var rows=JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm"))
 var ids={}
 for row in rows:
  assert(not ids.has(row[0]),row[0]);ids[row[0]]=true
 var textures=0;var faces=0;var probes=0;var foundations=0;var walls=0;var walked=0
 for m in models:
  var eye=Vector3(m.pivot[0],0,m.pivot[2])
  assert(await g.settle(eye),m.id)
  await physics_frame
  assert(g.resident.has(m.id) and g.model_visible(m.id) and g.replacement_mask.get_pixel(m.slot,0).r>.5,m.id)
  var row=g.by_id[m.id];assert(row[6]==m.modelId and row[7]==m.slot,m.id)
  assert(digest(FileAccess.get_file_as_bytes("res://world/"+m.id+".fm"))==m.packedSHA256,m.id)
  var body=g.resident[m.id];assert(body.get_child_count()==2,m.id)
  var shadow=body.get_node("DotClosedShadowProxy")
  assert(shadow.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
  assert(body.get_child(0).cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
  assert(shadow.mesh.get_surface_count()==1)
  assert(shadow.mesh.surface_get_array_index_len(0)/3<400)
  var mesh=body.get_child(0).mesh;assert(mesh.get_surface_count()==int(m.surfaces),m.id)
  var n=0;var tex=0;var blends=0;var cover=INF
  for i in mesh.get_surface_count():
   n+=mesh.surface_get_array_index_len(i)/3
   var mat=mesh.surface_get_material(i)
   assert(mat is StandardMaterial3D)
   if mat.albedo_texture:tex+=1
   if mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA:blends+=1
   for v in mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
    if v.y<-.12:
     var global=body.get_child(0).to_global(v)
     cover=minf(cover,g.surface_height(global)-global.y)
  print("MODEL ",m.id," faces ",n," textures ",tex," alpha ",blends," cover ",cover)
  assert(n==int(m.faces) and tex==int(m.textures) and blends==int(m.transparent),m.id)
  assert(cover<INF and cover>.08,m.id+" foundation")
  foundations+=1;faces+=n;textures+=tex
  var b=m.block.split("_");var cell=Vector2i(int(b[1]),int(b[2]))
  var p=Vector3(m.probe[0],0,m.probe[1]);p.y=g.surface_height(p)
  var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*100,p+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()])
  var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
  assert(not hit.is_empty() and g.east.live.get(cell)==hit.collider,m.id+" fallback collision")
  probes+=1
  var a=Vector3(m.wallProbeXZ[0][0],0,m.wallProbeXZ[0][1])
  var b2=Vector3(m.wallProbeXZ[1][0],0,m.wallProbeXZ[1][1])
  a.y=g.surface_height(a)+1.4;b2.y=a.y
  var wall=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b2,1,[g.player.get_rid(),g.car.get_rid()]))
  assert(not wall.is_empty() and wall.collider==g.east.live.get(cell) and absf(wall.normal.y)<.2,m.id+" wall collision")
  walls+=1
  var start=Vector3(a.x,0,a.z);var dir=Vector3(b2.x-a.x,0,b2.z-a.z).normalized()
  g.prioritize(start);await physics_frame
  g.driving=false;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO;g.heading=atan2(-dir.x,-dir.z)
  var blocked=false
  for step in 150:
   await physics_frame
   g.stream(g.player.position);g.motion(1./60.,1.,0.,false,false)
   for k in g.player.get_slide_collision_count():
    var contact=g.player.get_slide_collision(k)
    if absf(contact.get_normal().y)<.69 and contact.get_collider()==g.east.live.get(cell):blocked=true
   if blocked:break
  assert(blocked,m.id+" actual blocked walk")
  walked+=1
  assert(await g.settle(Vector3.ZERO))
  assert(not g.resident.has(m.id) and g.replacement_mask.get_pixel(int(m.slot),0).r<.5,m.id)
  assert(await g.settle(eye))
  assert(g.model_visible(m.id),m.id)
 print("PASS POST660 ",models.size()," models ",faces," triangles ",textures," textures ",probes," physical roof rays ",foundations," foundation checks; ",walls," wall rays; ",walked," blocked walks; reload")
 g.queue_free();await process_frame;quit()
