extends SceneTree
func _init():call_deferred("run")
func digest(b):
 var ctx=HashingContext.new();assert(ctx.start(HashingContext.HASH_SHA256)==OK)
 if not b.is_empty():assert(ctx.update(b)==OK)
 return ctx.finish().hex_encode()
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false)
 var models=JSON.parse_string(FileAccess.get_file_as_string("res://tools/district142-import-qa.json"))
 var ids={};var slots={}
 for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")):
  assert(not ids.has(row[0]) and not slots.has(row[7]),row[0]);ids[row[0]]=true;slots[row[7]]=true
 var textures=0;var faces=0;var roof_count=0;var walls=0;var walked=0;var paths=0;var retained_count=0;var seen_blocks={}
 var max_roof_error=0.;var excl=[g.player.get_rid(),g.car.get_rid()]
 for m in models:
  var focus=Vector3(m.pivot[0],0,m.pivot[2]);assert(await g.settle(focus));await physics_frame
  assert(g.resident.has(m.id) and g.model_visible(m.id) and g.replacement_mask.get_pixel(m.slot,0).r>.5,m.id)
  assert(g.by_id[m.id][6]==m.modelId and g.by_id[m.id][7]==m.slot,m.id)
  assert(digest(FileAccess.get_file_as_bytes("res://world/"+m.id+".fm"))==m.packedSHA256)
  assert(digest(FileAccess.get_file_as_bytes("res://world/"+m.collision.file))==m.collision.sha256)
  var body=g.resident[m.id];var mesh=body.get_child(0).mesh
  assert(body.get_child_count()==2 and body.get_node("DotClosedShadowProxy").cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
  assert(body.get_child(0).cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
  var fb=m.unverifiedFallback;var idx=int(fb.surface);var face=body.get_child(0)
  assert(face.get_surface_override_material(idx)==g.block_material,m.id+" original unverified facade fallback")
  assert(mesh.surface_get_array_index_len(idx)==int(fb.triangles)*3)
  var au=mesh.surface_get_arrays(idx)[Mesh.ARRAY_TEX_UV];assert(not au.is_empty())
  assert(fb.maxMapEdgeResidualM<.05 and fb.originalPlaceholderUVOnly and fb.verifiedSourceFacadeUnchanged)
  assert(mesh.get_surface_count()==int(m.surfaces))
  assert(body.get_node("DotClosedShadowProxy").mesh.surface_get_array_index_len(0)==int(m.shadowTriangles)*3)
  var nt=0;var nf=0
  for i in mesh.get_surface_count():
   nf+=mesh.surface_get_array_index_len(i)/3
   var mat=mesh.surface_get_material(i)
   if mat.albedo_texture:nt+=1
   var expected=m.transparentSurfaces.get(str(i),{})
   if expected.is_empty():assert(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
   else:
    assert(mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA)
    assert(absf(mat.albedo_color.a-float(expected.opacity))<.001 and (mat.albedo_texture!=null)==bool(expected.textured))
    print("SOURCE ALPHA ",m.id," surface ",i," opacity ",mat.albedo_color.a)
  assert(nf==int(m.faces) and nt==int(m.textures),m.id)
  textures+=nt;faces+=nf
  var cb:StaticBody3D
  if String(m.block).begins_with("block_"):
   cb=g.get_node(m.block)
  else:
   var parts=m.block.split("_");var cell=Vector2i(int(parts[1]),int(parts[2]))
   assert(g.east.live.has(cell));cb=g.east.live[cell]
  assert(cb!=null and cb.has_node("Source_"+m.id.replace(".","_")))
  # Actual retained faces for shared inner and outer blocks, counted once.
  var arrays=cb.get_child(0).mesh.surface_get_arrays(0);var vv:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var ii:PackedInt32Array=arrays[Mesh.ARRAY_INDEX];var own:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
  var replaced={}
  if String(m.block).begins_with("block_"):
   var config=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_retail_collisions.fm"))
   var entry=config.blocks[m.block]
   for r in entry.get("rows",[entry]):replaced[int(r.slot)]=true
  else:
   for r in g.east.owner_collision_records[m.block]:replaced[int(r.slot)]=true
  var retained=PackedVector3Array()
  for i in range(0,ii.size(),3):
   if replaced.has(int(own[ii[i]].x)):continue
   retained.append(vv[ii[i]]);retained.append(vv[ii[i+1]]);retained.append(vv[ii[i+2]])
  var actual=PackedVector3Array()
  for child in cb.get_children():
   if child is CollisionShape3D and not String(child.name).begins_with("Source_"):actual=child.shape.get_faces()
  assert(retained.size()==actual.size() and digest(retained.to_byte_array())==digest(actual.to_byte_array()),m.id+" retained faces")
  if not seen_blocks.has(m.block):retained_count+=retained.size()/3;seen_blocks[m.block]=true
  for q in m.roofProbes:
   var p=Vector3(q.xz[0],q.y,q.xz[1])
   var hit=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*30,p-Vector3.UP*.1,1,excl))
   assert(not hit.is_empty() and hit.collider==cb,m.id+" "+str(q))
   var hit_owner=cb.shape_owner_get_owner(cb.shape_find_owner(hit.shape))
   assert(String(hit_owner.name)=="Source_"+m.id.replace(".","_"),m.id+" wrong source "+str(q)+" "+String(hit_owner.name))
   var err=absf(hit.position.y-float(q.y));max_roof_error=maxf(max_roof_error,err)
   assert(err<.025,m.id+" physical roof error "+str(err));roof_count+=1
   var above=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*20,p+Vector3.UP*.12,1,excl))
   assert(above.is_empty(),m.id+" phantom collision above roof "+str(q))
  for q in m.get("verticalTrimChecks",[]):
   var a0=Vector3(q.start[0],q.y,q.start[1]);var b0=Vector3(q.end[0],q.y,q.end[1])
   var hit=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a0,b0,1,excl))
   assert(not hit.is_empty() and hit.collider==cb and absf(hit.normal.y)<.2,m.id+" vertical trim wall "+str(q))
   assert(String(cb.shape_owner_get_owner(cb.shape_find_owner(hit.shape)).name)=="Source_"+m.id.replace(".","_"))
   print("VERTICAL TRIM WALL ",m.id," ",hit.position)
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
  # Parallel frontage walks in both directions, including old road-edge cases.
  var p0=Vector3(m.frontageWalk[0][0],0,m.frontageWalk[0][1]);var p1=Vector3(m.frontageWalk[1][0],0,m.frontageWalk[1][1])
  for reverse in [false,true]:
   start=p1 if reverse else p0;var finish=p0 if reverse else p1
   dir=(finish-start).normalized();assert(await g.settle(start))
   g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO;g.heading=atan2(-dir.x,-dir.z)
   var progress=0.;var contact_count=0;var grounded=0;var target=start.distance_to(finish)-.5
   for step in 700:
    await physics_frame;g.stream(g.player.position);g.motion(1./60.,1.,0.,false,false)
    progress=(g.player.position-start).dot(dir)
    if g.player.is_on_floor():grounded+=1
    for k in g.player.get_slide_collision_count():
     var hit=g.player.get_slide_collision(k)
     if absf(hit.get_normal().y)<.65:contact_count+=1
    if progress>=target:break
   print("FRONTAGE ",m.id," ",reverse," progress ",progress," grounded ",grounded," walls ",contact_count)
   assert(progress>=target and grounded>100 and contact_count==0)
   paths+=1
  assert(await g.settle(Vector3.ZERO));assert(not g.resident.has(m.id) and g.replacement_mask.get_pixel(m.slot,0).r<.5,m.id)
  assert(await g.settle(focus));assert(g.model_visible(m.id))
 # Independent runtime seam rays from both sides of each shared legal edge.
 var center=Vector3(models[3].pivot[0],0,models[3].pivot[2]);assert(await g.settle(center));await physics_frame
 for m in models:assert(g.resident.has(m.id) and g.model_visible(m.id) and g.replacement_mask.get_pixel(m.slot,0).r>.5,m.id+" atomic group visibility")
 var seams=JSON.parse_string(FileAccess.get_file_as_string("res://tools/district142-shared-roof-qa.json"));var max_seam=0.
 for seam in seams:
  var hits=[];var k=0
  for xz in [seam.a,seam.b]:
   var a=Vector3(xz[0],0,xz[1]);var hit=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a+Vector3.UP*100,a-Vector3.UP*80,1,excl))
   assert(not hit.is_empty(),"roof seam gap "+str(seam));var cb=hit.collider
   assert(String(cb.shape_owner_get_owner(cb.shape_find_owner(hit.shape)).name)=="Source_"+String(seam.ids[k]).replace(".","_"),"roof seam wrong owner "+str(seam));hits.append(hit.position.y);k+=1
  var d=absf(hits[0]-hits[1]);max_seam=maxf(max_seam,d);assert(d<.015,"roof seam level difference "+str(d))
 print("PASS group seam paired rays ",seams.size()*2," max adjacent difference ",max_seam)
 print("PASS district142 ",models.size()," models ",faces," near/far triangles ",textures," textures ",roof_count," physical roof rays/no phantom heights; max error ",max_roof_error," ",walls," wall rays ",walked," blocked walks; ",paths," clear frontage walks; ",retained_count," retained collision triangles; fallback reload")
 g.queue_free();await process_frame;quit()
