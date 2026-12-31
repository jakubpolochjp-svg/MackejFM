extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/dot95.json"))
	var fronts={
		"BU.29274826":[Vector3(553.9350,0,367.2750),Vector3(0.93069,0,-0.36581)],
		"BU.29274823":[Vector3(562.6450,0,388.8050),Vector3(0.93062,0,-0.36600)],
		"BU.29274817":[Vector3(504.6050,0,463.1800),Vector3(0.23491,0,0.97202)],
		"BU.29274998":[Vector3(578.3400,0,375.2550),Vector3(-0.93380,0,0.35781)],
		"BU.29274810":[Vector3(488.0250,0,510.8950),Vector3(-0.98486,0,0.17334)],
		"BU.29274860":[Vector3(515.65,0,480.48),Vector3(-.265,0,-.965)],
		"BU.29274991":[Vector3(538.2850,0,480.1400),Vector3(-0.27079,0,-0.96264)]
	}
	var probes=0
	for model in qa:
		var id:String=model.id
		var point=fronts[id][0]
		var normal=fronts[id][1].normalized()
		assert(await g.settle(point))
		await physics_frame
		assert(g.model_visible(id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5,id)
		assert(g.by_id[id][6]==model.modelId)
		var mesh=g.resident[id].get_child(0).mesh
		var faces=0
		assert(mesh.get_surface_count()==int(model.surfaces))
		for s in mesh.get_surface_count():
			faces+=mesh.surface_get_array_index_len(s)/3
		assert(faces==int(model.faces))
		assert(model.glassClearance>.05 and model.foundationCover>.15 and model.roofIoU>.99)
		for offset in [-3.,0.,3.]:
			var p=point+normal.cross(Vector3.UP)*offset
			p.y=g.surface_height(p)+1.2
			var ray=PhysicsRayQueryParameters3D.create(p+normal*1.6,p-normal*1.6,1,[g.player.get_rid(),g.car.get_rid()])
			var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
			assert(not hit.is_empty() and abs(hit.normal.y)<.2 and hit.position.distance_to(p)<.18,id)
			probes+=1
	assert(probes==21)
	# Keep both fallback masks synchronized if only one member is resident.
	var a=g.location(g.by_id[qa[0].id])
	var b=g.location(g.by_id[qa[1].id])
	assert(g.pair_members(qa[0].id).has(qa[1].id))
	for side in [0,1]:
		var origin=a if side==0 else b
		var axis=(a-b).normalized() if side==0 else (b-a).normalized()
		assert(await g.settle(origin))
		assert(await g.settle(origin+axis*210.))
		assert(g.resident.has(qa[side].id) and not g.resident.has(qa[1-side].id))
		for item in [qa[0],qa[1]]:
			assert(not g.model_visible(item.id) and g.replacement_mask.get_pixel(int(item.slot),0).r<.5)
		assert(await g.settle(origin))
		for item in [qa[0],qa[1]]:assert(g.model_visible(item.id) and g.resident[item.id].visible)
	assert(await g.settle(Vector3.ZERO))
	for model in qa:assert(not g.model_visible(model.id))
	print("PASS DOT95 ",probes," street wall probes, 7 original exteriors, no duplicate fallback")
	g.queue_free();await process_frame;quit()
