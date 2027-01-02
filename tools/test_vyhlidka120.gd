extends SceneTree
func _init():call_deferred("run")
func digest(b):
 var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(b);return ctx.finish().hex_encode()
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false)
 var models=JSON.parse_string(FileAccess.get_file_as_string("res://tools/vyhlidka120-import-qa.json"))
 var ids={};var slots={}
 for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")):
  assert(not ids.has(row[0]) and not slots.has(row[7]),row[0]);ids[row[0]]=true;slots[row[7]]=true
 var focus=Vector3(1465.5,0,-507.0);assert(await g.settle(focus));await physics_frame
 var textures=0;var faces=0;var far=0;var roof_count=0;var walls=0;var walked=0
 var max_roof_error=0.
 var excl=[g.player.get_rid(),g.car.get_rid()]
 for m in models:
  assert(g.resident.has(m.id) and g.model_visible(m.id) and g.replacement_mask.get_pixel(m.slot,0).r>.5,m.id)
  assert(g.by_id[m.id][6]==m.modelId and g.by_id[m.id][7]==m.slot,m.id)
  assert(digest(FileAccess.get_file_as_bytes("res://world/"+m.id+".fm"))==m.packedSHA256)
  assert(digest(FileAccess.get_file_as_bytes("res://world/"+m.collision.file))==m.collision.sha256)
  var body=g.resident[m.id];var mesh=body.get_child(0).mesh
  assert(body.get_child_count()==2 and body.get_node("DotClosedShadowProxy").cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
  assert(body.get_child(0).cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
  assert(mesh.get_surface_count()==int(m.surfaces))
  assert(body.get_node("DotClosedShadowProxy").mesh.surface_get_array_index_len(0)==int(m.shadowTriangles)*3)
  var nt=0;var nf=0;var nfar=0
  for i in mesh.get_surface_count():
   var n=mesh.surface_get_array_index_len(i);nf+=n/3
   var mat=mesh.surface_get_material(i)
   if mat.albedo_texture:nt+=1
   assert(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
   var rr=g.assets.detail[m.id][i]
   if rr.is_empty():nfar+=n/3
   else:
    var count=0;var last_end=0
    for j in range(0,rr.size(),2):
     assert(int(rr[j])>=last_end and int(rr[j])%3==0 and int(rr[j+1])%3==0)
     last_end=int(rr[j])+int(rr[j+1]);assert(last_end<=n);count+=int(rr[j+1])
    nfar+=count/3
  assert(nf==int(m.faces) and nt==int(m.textures) and nfar==int(m.farFaces),m.id)
  textures+=nt;faces+=nf;far+=nfar
  var parts=m.block.split("_");var cell=Vector2i(int(parts[1]),int(parts[2]))
  assert(g.east.live.has(cell));var cb=g.east.live[cell]
  assert(cb.has_node("Source_"+m.id.replace(".","_")))
  for q in m.roofProbes:
   var p=Vector3(q.xz[0],q.y,q.xz[1])
   var hit=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*30,p-Vector3.UP*.1,1,excl))
   assert(not hit.is_empty() and hit.collider==cb,m.id+" "+str(q))
   var err=absf(hit.position.y-float(q.y));max_roof_error=maxf(max_roof_error,err)
   if err>.005:print("ROOF_EDGE",m.id," ",q," hit ",hit.position," err ",err)
   assert(err<.025,m.id+" physical roof error "+str(err));roof_count+=1
   var above=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*20,p+Vector3.UP*.12,1,excl))
   assert(above.is_empty(),m.id+" phantom collision above roof "+str(q))
  var a=Vector3(m.wallProbeXZ[0][0],0,m.wallProbeXZ[0][1]);var b=Vector3(m.wallProbeXZ[1][0],0,m.wallProbeXZ[1][1])
  a.y=g.surface_height(a)+1.4;b.y=a.y
  var wall=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,excl))
  print("WALL ",m.id," ",wall)
  assert(not wall.is_empty() and wall.collider==cb and absf(wall.normal.y)<.2,m.id+" exact wall");walls+=1
  var start=Vector3(a.x,0,a.z);var dir=Vector3(b.x-a.x,0,b.z-a.z).normalized()
  g.prioritize(start);await physics_frame
  g.driving=false;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO;g.heading=atan2(-dir.x,-dir.z)
  var blocked=false
  for step in 210:
   await physics_frame;g.stream(g.player.position);g.motion(1./60.,1.,0.,false,false)
   for k in g.player.get_slide_collision_count():
    var contact=g.player.get_slide_collision(k)
    if absf(contact.get_normal().y)<.69 and contact.get_collider()==cb:blocked=true
   if blocked:break
  assert(blocked,m.id+" actual blocked walk");walked+=1
  assert(await g.settle(focus));await physics_frame
 # Physically walk the open passage between these buildings both directions.
 var paths=[[Vector3(1461.71109,0,-501.72164),Vector3(1449.28891,0,-508.17836)],[Vector3(1476.70739,0,-514.45182),Vector3(1482.42452,0,-527.23127)]]
 for path in paths:
  var a0=path[0];var b0=path[1]
  for reverse in [false,true]:
   var start=b0 if reverse else a0;var finish=a0 if reverse else b0
   var dir=(finish-start).normalized();assert(await g.settle(start))
   g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO;g.heading=atan2(-dir.x,-dir.z)
   var progress=0.;var contact_count=0;var grounded=0
   for step in 700:
    await physics_frame;g.stream(g.player.position);g.motion(1./60.,1.,0.,false,false)
    progress=(g.player.position-start).dot(dir)
    if g.player.is_on_floor():grounded+=1
    for k in g.player.get_slide_collision_count():
     var hit=g.player.get_slide_collision(k)
     if absf(hit.get_normal().y)<.65:contact_count+=1
    if progress>=13.5:break
   print("GAP ",reverse," progress ",progress," grounded ",grounded," walls ",contact_count)
   assert(progress>=13.5 and grounded>100 and contact_count==0)
 assert(await g.settle(Vector3.ZERO))
 for row in models:assert(not g.resident.has(row.id) and g.replacement_mask.get_pixel(row.slot,0).r<.5,row.id)
 assert(await g.settle(focus))
 for row in models:assert(g.model_visible(row.id),row.id)
 print("PASS vyhlidka120 ",models.size()," models ",faces," near ",far," far triangles ",textures," textures ",roof_count," exact roof rays/no phantom heights; max error ",max_roof_error," ",walls," wall rays ",walked," blocked walks; 4 open passage walks; fallback reload")
 g.queue_free();await process_frame;quit()
