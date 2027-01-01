extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var models=JSON.parse_string(FileAccess.get_file_as_string("res://tools/html92.json"))
	# Match retained HTML parcels and the exact DOT successor for upgraded slots.
	var replacements={}
	for version in [103,104]:
		for item in JSON.parse_string(FileAccess.get_file_as_string("res://tools/dot%d.json"%version)):
			replacements[item.id]=item
	assert(replacements.size()==59)
	var owners=JSON.parse_string(FileAccess.get_file_as_string("res://world/suburb_owners.fm"))
	var cells={}
	for k in owners:
		var b=k.split("_")
		for i in range(1,owners[k].size(),2):
			var slot=int(owners[k][i])
			if slot>=787 and slot<787+models.size():
				if not cells.has(slot):cells[slot]=[]
				cells[slot].append(Vector2i(int(b[1]),int(b[2])))
	var faces=0
	var images={}
	var probes=0
	for m in models:
		var slot=int(m.slot)
		if replacements.has(m.id):
			var item=replacements[m.id]
			assert(item.slot==m.slot and item.old==m.triangles and g.by_id[m.id][6]==item.modelId)
			m.triangles=item.faces
		var p=Vector3(m.roof[0],0,m.roof[1])
		if not g.resident.has(m.id) or not cells[slot].all(func(c):return g.east.live.has(c)) or p.distance_to(g.focus)>95:
			assert(await g.settle(p))
			await physics_frame
		assert(g.model_visible(m.id) and g.replacement_mask.get_pixel(slot,0).r>.5,m.id)
		var body=g.resident[m.id]
		assert(body.get_child_count()==1)
		var mesh=body.get_child(0).mesh
		var n=0
		var textured=false
		for i in mesh.get_surface_count():
			n+=mesh.surface_get_array_index_len(i)/3
			var mat=mesh.surface_get_material(i)
			if mat.albedo_texture:
				textured=true
				images[mat.albedo_texture.get_instance_id()]=true
		assert((textured or n>=1000) and n==int(m.triangles),m.id)
		faces+=n
		p.y=g.surface_height(p)
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*100,p+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if not hit.is_empty() and cells[slot].any(func(c):return g.east.live.get(c)==hit.collider):probes+=1
		else:print("PROBE FAIL ",m.id)
	assert(probes==models.size())
	assert(await g.settle(Vector3.ZERO))
	for m in models:assert(not g.resident.has(m.id) and g.replacement_mask.get_pixel(int(m.slot),0).r<.5)
	print("PASS HTML92 ",probes," buildings and collisions, ",faces," triangles, ",images.size()," textures")
	g.queue_free();await process_frame;quit()
