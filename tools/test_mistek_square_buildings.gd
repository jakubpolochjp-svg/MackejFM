extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/mistek_square_buildings_qa.json"))
	var focus=Vector3(-450.,0.,1145.)
	assert(await g.settle(focus));await physics_frame
	var textures=0;var faces=0;var textures_seen={};var rays=0;var walks=0
	for model in data.objects:
		var id:String=model.id
		assert(g.resident.has(id) and g.model_visible(id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5,id)
		assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+id+".fm"))=="inline:"+model.packedSHA256,id)
		var body=g.resident[id];assert(body.get_child_count()==1)
		var mesh=body.get_child(0).mesh;assert(mesh.get_surface_count()==model.materials.size())
		for i in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(i);var m=mesh.surface_get_material(i);var q=model.materials[i]
			assert(m is StandardMaterial3D and a[Mesh.ARRAY_INDEX].size()/3==int(q.faces) and a[Mesh.ARRAY_VERTEX].size()==int(q.vertices))
			assert(absf(m.roughness-q.roughness)<.002 and absf(m.metallic-q.metallic)<.002)
			assert((m.albedo_texture!=null)==(q.imageKey!=null))
			if q.imageKey!=null:
				textures+=1
				var key:String=q.imageKey;var instance=m.albedo_texture.get_instance_id()
				if textures_seen.has(key):assert(textures_seen[key]==instance,key)
				else:textures_seen[key]=instance
			faces+=int(q.faces)
		var block=model.ownerBlocks[0].split("_");var cell=Vector2i(int(block[1]),int(block[2]));assert(g.east.live.has(cell),id)
		var proxy=g.east.live[cell]
		var point=Vector3(model.roofProbeXZ[0],0.,model.roofProbeXZ[1]);point.y=g.surface_height(point)
		var roof=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(point+Vector3.UP*50,point+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()]))
		assert(not roof.is_empty() and roof.collider==proxy,id+" roof")
		var q=model.wallProbeXZ;var start=Vector3(q[0][0],0.,q[0][1]);start.y=g.surface_height(start)+1.2
		var end=Vector3(q[1][0],start.y,q[1][1])
		var wall=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start,end,1,[g.player.get_rid(),g.car.get_rid()]))
		assert(not wall.is_empty() and wall.collider==proxy and absf(wall.normal.y)<.2,id+" wall")
		rays+=2
		# Actual character walking toward original solid exterior stays blocked.
		g.prioritize(start);await physics_frame
		g.driving=false;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO
		var dir=end-start;dir.y=0.;dir=dir.normalized();g.heading=atan2(-dir.x,-dir.z)
		var hit=false
		for i in int(hz*2.):
			g.motion(1./hz,1.,0.,false,false);await physics_frame
			for c in g.player.get_slide_collision_count():
				var contact=g.player.get_slide_collision(c)
				if contact.get_collider()==proxy and absf(contact.get_normal().y)<.69:hit=true
			if hit:break
		assert(hit,id+" actual wall walk "+str(g.player.position))
		walks+=1
		print("SOURCE MODEL ",id," faces ",model.faces," slot ",model.slot," collision OK")
	assert(faces==20190 and textures_seen.size()==8 and data.objects.size()==14)
	assert(await g.settle(Vector3.ZERO))
	for model in data.objects:assert(not g.resident.has(model.id) and g.replacement_mask.get_pixel(int(model.slot),0).r<.5)
	assert(await g.settle(focus))
	for model in data.objects:assert(g.model_visible(model.id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5)
	print("PASS original Mistek square 14 direct source buildings, ",faces," faces, ",textures," textured surfaces, 8 exact shared source textures, ",rays," rays, ",walks," actual blocked walks, unload/reload at ",hz," Hz")
	g.queue_free();await process_frame;quit()
