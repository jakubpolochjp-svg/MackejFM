extends SceneTree
func _init():call_deferred("run")
func digest(b):
 var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(b);return ctx.finish().hex_encode()
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false)
 var models=JSON.parse_string(FileAccess.get_file_as_string("res://tools/pavilions117-import-qa.json"))
 var ids={}
 for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")):
  assert(not ids.has(row[0]),row[0]);ids[row[0]]=true
 var focus=Vector3(models[1].pivot[0],0,models[1].pivot[2]);assert(await g.settle(focus));await physics_frame
 var textures=0;var faces=0;var roof_count=0;var walls=0;var walked=0
 var cell=Vector2i(8,22)
 for m in models:
  assert(g.resident.has(m.id) and g.model_visible(m.id) and g.replacement_mask.get_pixel(m.slot,0).r>.5,m.id)
  assert(g.by_id[m.id][6]==m.modelId and g.by_id[m.id][7]==m.slot,m.id)
  assert(g.pair_members(m.id).size()==3)
  assert(digest(FileAccess.get_file_as_bytes("res://world/"+m.id+".fm"))==m.packedSHA256)
  assert(digest(FileAccess.get_file_as_bytes("res://world/"+m.collision.file))==m.collision.sha256)
  var body=g.resident[m.id];var mesh=body.get_child(0).mesh
  assert(body.get_child_count()==2 and body.get_node("DotClosedShadowProxy").cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
  assert(body.get_child(0).cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
  assert(mesh.get_surface_count()==int(m.surfaces))
  var nt=0;var nf=0;var alpha=0
  for i in mesh.get_surface_count():
   nf+=mesh.surface_get_array_index_len(i)/3
   var mat=mesh.surface_get_material(i)
   if mat.albedo_texture:nt+=1
   if mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA:alpha+=1
  assert(nf==int(m.faces) and nt==int(m.textures) and alpha==int(m.transparent),m.id)
  textures+=nt;faces+=nf
  var p=Vector3(m.probe[0],0,m.probe[1]);p.y=g.surface_height(p)
  var excl=[g.player.get_rid(),g.car.get_rid()]
  var hit=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*30,p+Vector3.UP*.1,1,excl))
  print("ROOF ",m.id," hit ",hit.get("position")," expected ",m.expectedRoofY)
  assert(not hit.is_empty() and hit.collider==g.east.live.get(cell) and absf(hit.position.y-float(m.expectedRoofY))<.035,m.id+" exact roof")
  var above=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*12,p+Vector3.UP*6,1,excl))
  assert(above.is_empty(),m.id+" old tall proxy remains")
  roof_count+=1
  var a=Vector3(m.wallProbeXZ[0][0],0,m.wallProbeXZ[0][1]);var b=Vector3(m.wallProbeXZ[1][0],0,m.wallProbeXZ[1][1])
  a.y=g.surface_height(a)+1.4;b.y=a.y
  var wall=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,excl))
  assert(not wall.is_empty() and wall.collider==g.east.live.get(cell) and absf(wall.normal.y)<.2,m.id+" exact wall");walls+=1
  var start=Vector3(a.x,0,a.z);var dir=Vector3(b.x-a.x,0,b.z-a.z).normalized()
  g.prioritize(start);await physics_frame
  g.driving=false;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO;g.heading=atan2(-dir.x,-dir.z)
  var blocked=false
  for step in 150:
   await physics_frame;g.stream(g.player.position);g.motion(1./60.,1.,0.,false,false)
   for k in g.player.get_slide_collision_count():
    var contact=g.player.get_slide_collision(k)
    if absf(contact.get_normal().y)<.69 and contact.get_collider()==g.east.live.get(cell):blocked=true
   if blocked:break
  assert(blocked,m.id+" actual blocked walk");walked+=1
 # Test both gaps with actual player movement perpendicular to the row.
 var gap_count=0
 for i in 2:
  var left=models[i];var right=models[i+1]
  var a=Vector3(left.pivot[0],0,left.pivot[2]);var b=Vector3(right.pivot[0],0,right.pivot[2])
  var centre=(a+b)*.5;var d=(b-a).normalized();var t=Vector3(d.z,0,-d.x)
  var start=centre-t*5.;var finish=centre+t*5.
  assert(await g.settle(start))
  g.prioritize(start);await physics_frame
  g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO;g.heading=atan2(-t.x,-t.z)
  var progress=0.;var contact_count=0;var grounded=0
  for step in 540:
   await physics_frame;g.stream(g.player.position);g.motion(1./60.,1.,0.,false,false)
   progress=(g.player.position-start).dot(t)
   if g.player.is_on_floor():grounded+=1
   for k in g.player.get_slide_collision_count():
    var hit=g.player.get_slide_collision(k)
    if absf(hit.get_normal().y)<.65:contact_count+=1
   if progress>=9.6:break
  print("GAP ",i," progress ",progress," grounded ",grounded," walls ",contact_count)
  assert(progress>=9.6 and grounded>100 and contact_count==0)
  gap_count+=1
 assert(await g.settle(focus))
 var m= models[1];var removed=g.resident[m.id];g.resident.erase(m.id);g.refresh_pair_visibility(m.id)
 for row in models:assert(not g.model_visible(row.id) and g.replacement_mask.get_pixel(row.slot,0).r<.5,row.id)
 g.resident[m.id]=removed;g.refresh_pair_visibility(m.id)
 for row in models:assert(g.model_visible(row.id),row.id)
 assert(await g.settle(Vector3.ZERO))
 for row in models:assert(not g.resident.has(row.id) and g.replacement_mask.get_pixel(row.slot,0).r<.5,row.id)
 assert(await g.settle(focus))
 for row in models:assert(g.model_visible(row.id),row.id)
 print("PASS pavilions117 ",models.size()," models ",faces," triangles ",textures," textures ",roof_count," exact roof rays/no phantom heights ",walls," wall rays ",walked," blocked walks ",gap_count," clear physical gaps; atomic fallback reload")
 g.queue_free();await process_frame;quit()
