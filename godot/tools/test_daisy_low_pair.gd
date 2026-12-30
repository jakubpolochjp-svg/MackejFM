extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/daisy_import_low_pair_qa.json"))
	var focus=Vector3(1268,0,494);assert(await g.settle(focus));await physics_frame
	var block=g.east.live[Vector2i(24,16)]
	var source_children=0
	for child in block.get_children():
		if child is CollisionShape3D and String(child.name).begins_with("Source_"):source_children+=1
	assert(source_children==2)
	# The retained collision triangles must exactly equal the original
	# block faces excluding only the two reviewed owner slots.
	var arrays=block.get_child(0).mesh.surface_get_arrays(0)
	var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX];var slots:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
	var expected=PackedVector3Array();var removed=0
	for i in range(0,ix.size(),3):
		if int(slots[ix[i]].x) in [766,767]:removed+=1;continue
		expected.append(v[ix[i]]);expected.append(v[ix[i+1]]);expected.append(v[ix[i+2]])
	var retained:ConcavePolygonShape3D
	for child in block.get_children():
		if child is CollisionShape3D and not String(child.name).begins_with("Source_"):retained=child.shape
	assert(retained!=null and retained.get_faces()==expected and removed>0)

	var rays=0;var walks=0
	for model in data.models:
		var id:String=model.mapId;assert(g.model_visible(id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5,id)
		assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+id+".fm"))=="inline:"+model.packedSHA256,id)
		assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+model.replacementCollision.file))=="inline:"+model.replacementCollision.sha256,id)
		var q=model.replacementCollision.sourceOnlyProbeXZ;var p=Vector3(q[0],0.,q[1]);p.y=g.surface_height(p)
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*30,p+Vector3.UP*.15,1,[g.car.get_rid(),g.player.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		print("SOURCE ONLY ",id," ",hit)
		assert(not hit.is_empty() and hit.collider==block and hit.position.y>p.y+1.,id+" source-only physical roof")
		var t=model.wallProbeXZ;var start=Vector3(t[0][0],0,t[0][1]);start.y=g.surface_height(start)+1.2
		var end=Vector3(t[1][0],start.y,t[1][1]);ray=PhysicsRayQueryParameters3D.create(start,end,1,[g.car.get_rid(),g.player.get_rid()])
		hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not hit.is_empty() and hit.collider==block,id+" source-only wall")
		rays+=2
		g.driving=false;g.prioritize(start);await physics_frame
		g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO
		var dir=end-start;dir.y=0.;dir=dir.normalized();g.heading=atan2(-dir.x,-dir.z)
		var stopped=false
		for i in hz*4:
			g.motion(1./hz,1.,0.,false,false);await physics_frame
			for c in g.player.get_slide_collision_count():
				var contact=g.player.get_slide_collision(c)
				if contact.get_collider()==block and absf(contact.get_normal().y)<.69:stopped=true
			if stopped:break
		assert(stopped,id+" blocked walk")
		walks+=1
	assert(await g.settle(Vector3.ZERO))
	for model in data.models:assert(not g.resident.has(model.mapId) and g.replacement_mask.get_pixel(int(model.slot),0).r<.5)
	assert(await g.settle(focus))
	for model in data.models:assert(g.model_visible(model.mapId))
	print("PASS two reviewed legal Daisy source models, ",rays," exact new collision probes and ",walks," actual walking contacts, atomic pair, ",hz," Hz")
	g.queue_free();await process_frame;quit()
