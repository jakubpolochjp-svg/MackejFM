extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	var entries=JSON.parse_string(FileAccess.get_file_as_string("res://tools/native105.json"))
	assert(entries.size()==15)
	for id in entries:
		var row=g.by_id[id]
		var probe=entries[id][5]
		var point=Vector3(probe[0],0,probe[1])
		assert(await g.settle(point))
		await physics_frame
		assert(g.model_visible(id) and g.replacement_mask.get_pixel(int(row[7]),0).r>.5)
		var mesh=g.resident[id].get_child(0)
		var verts=PackedVector3Array()
		for i in mesh.mesh.get_surface_count():verts.append_array(mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX])
		var count=0
		for v in verts:
			if v.y<-.60:
				var pos=mesh.to_global(v)
				assert(pos.y<g.surface_height(pos),id+" above "+str(pos.y-g.surface_height(pos)))
				count+=1
		assert(count>0)
		point.y=g.surface_height(point)
		var ray=PhysicsRayQueryParameters3D.create(point+Vector3.UP*60,point+Vector3.UP,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not hit.is_empty() and hit.position.y>point.y+2,id)
		print(id," base samples ",count," collision height ",hit.position.y-point.y)
	assert(await g.settle(Vector3.ZERO))
	for slot in range(1043,1058):assert(g.replacement_mask.get_pixel(slot,0).r<.5)
	print("PASS native105")
	g.queue_free()
	await process_frame
	quit()
