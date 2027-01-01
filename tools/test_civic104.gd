extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	for id in ["BU.29287976","BU.29287978"]:
		var row=g.by_id[id]
		var point=Vector3(row[2],0,row[4])
		assert(await g.settle(point))
		await physics_frame
		assert(g.model_visible(id) and g.replacement_mask.get_pixel(int(row[7]),0).r>.5)
		var mesh=g.resident[id].get_child(0)
		var verts=mesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var count=0
		for v in verts:
			if v.y<-.8:
				var pos=mesh.to_global(v)
				assert(pos.y<g.surface_height(pos),id)
				count+=1
		assert(count>0)
		point.y=g.surface_height(point)
		var ray=PhysicsRayQueryParameters3D.create(point+Vector3.UP*60,point+Vector3.UP,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not hit.is_empty() and hit.position.y>point.y+4,id)
		print(id," base samples ",count," collision height ",hit.position.y-point.y)
	assert(await g.settle(Vector3.ZERO))
	for slot in [1041,1042]:assert(g.replacement_mask.get_pixel(slot,0).r<.5)
	print("PASS civic104")
	g.queue_free()
	await process_frame
	quit()
