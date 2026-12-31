extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/dot94.json"))
	var fronts={"BU.29274623":[Vector3(526.1,0,238.33),Vector3(-.94,0,.34)],"BU.29274575":[Vector3(613.27,0,219.95),Vector3(.994,0,-.106)],"BU.29275749":[Vector3(672.77,0,195.79),Vector3(-.107,0,-.994)]}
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
	assert(probes==9)
	assert(await g.settle(Vector3.ZERO))
	for model in qa:assert(not g.model_visible(model.id))
	print("PASS DOT94 ",probes," street wall probes, 3 original exteriors, no duplicate fallback")
	g.queue_free();await process_frame;quit()
