extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/dot96.json"))
	var fronts={
		"BU.29275583":[Vector3(574.39500,0,419.42500),Vector3(0.930620,0,-0.365986)],
		"BU.29274812":[Vector3(609.11000,0,508.92000),Vector3(0.921559,0,-0.388238)],
		"BU.29274684":[Vector3(753.60000,0,274.26000),Vector3(-0.993502,0,0.113814)],
		"BU.29274808":[Vector3(541.26500,0,536.56000),Vector3(-0.614650,0,0.788800)],
		"BU.29274809":[Vector3(508.85000,0,534.07000),Vector3(-0.691905,0,0.721988)],
		"BU.29275001":[Vector3(772.68500,0,182.90500),Vector3(0.808498,0,-0.588499)],
		"BU.29275004":[Vector3(762.63500,0,169.56000),Vector3(0.789141,0,-0.614212)],
		"BU.29275423":[Vector3(785.98000,0,164.31500),Vector3(-0.800120,0,0.599841)],
		"BU.29275787":[Vector3(818.16500,0,185.37500),Vector3(-0.321239,0,-0.946998)],
		"BU.29275758":[Vector3(819.64500,0,164.16500),Vector3(0.321526,0,0.946901)],
		"BU.29275425":[Vector3(898.30000,0,161.29000),Vector3(0.935625,0,-0.352995)],
		"BU.29274347":[Vector3(927.58500,0,153.64000),Vector3(-0.949713,0,0.313123)]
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
	assert(probes==36)
	assert(await g.settle(Vector3.ZERO))
	for model in qa:assert(not g.model_visible(model.id))
	print("PASS DOT96 ",probes," street wall probes, 12 original exteriors, no duplicate fallback")
	g.queue_free();await process_frame;quit()
