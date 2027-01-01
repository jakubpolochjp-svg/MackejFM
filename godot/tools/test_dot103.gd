extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var models=JSON.parse_string(FileAccess.get_file_as_string("res://tools/dot103.json"))
	var sources={}
	assert(models.size()==15)
	for item in models:
		assert(not sources.has(item.sha256))
		sources[item.sha256]=true
		assert(item.residual<.10 and item.roofIoU>.99)
		assert(item.foundationCover>.25)
		assert(item.glassClearance==null or item.glassClearance>.06)
		assert(item.adjacentOverlapM2.is_empty())
	var owners=JSON.parse_string(FileAccess.get_file_as_string("res://world/suburb_owners.fm"))
	owners.merge(JSON.parse_string(FileAccess.get_file_as_string("res://world/block_owners.fm")))
	var cells={}
	for k in owners:
		var b=k.split("_")
		for i in range(1,owners[k].size(),2):
			var slot=int(owners[k][i])
			if models.any(func(entry):return entry.slot==slot):
				assert(not cells.has(slot))
				cells[slot]=Vector2i(int(b[1]),int(b[2]))
	var faces=0
	var images={}
	var probes=0
	for m in models:
		var row=g.by_id[m.id]
		assert(row[6]==m.modelId and row[7]==m.slot)
		var slot=int(m.slot)
		var p=Vector3(row[2],0,row[4])
		if not g.resident.has(m.id) or (not g.east.live.has(cells[slot])) or p.distance_to(g.focus)>95:
			assert(await g.settle(p))
			await physics_frame
		assert(g.model_visible(m.id) and g.replacement_mask.get_pixel(slot,0).r>.5,m.id)
		var body=g.resident[m.id]
		assert(body.get_child_count()==1)
		var mesh=body.get_child(0).mesh
		assert(mesh.get_surface_count()==int(m.surfaces))
		for member in g.pair_members(m.id):
			assert(g.model_visible(member) and g.resident[member].visible,member)
		var n=0
		var cover=INF
		var textured=false
		for i in mesh.get_surface_count():
			n+=mesh.surface_get_array_index_len(i)/3
			for vertex in mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
				if vertex.y<-.1:
					var v=body.get_child(0).to_global(vertex)
					cover=min(cover,g.surface_height(v)-v.y)
			var mat=mesh.surface_get_material(i)
			if mat.albedo_texture:
				textured=true
				images[mat.albedo_texture.get_instance_id()]=true
		assert(textured and n==int(m.faces),m.id)
		print(m.id," cover ",cover)
		assert(cover<INF and cover>.15,m.id)
		faces+=n
		p.y=g.surface_height(p)
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*100,p+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if not hit.is_empty() and (hit.collider==g.east.live[cells[slot]]):probes+=1
		else:print("PROBE FAIL ",m.id)
		if m.id=="OB.295291078":
			# Separate parcel OB.292337488 west of Kamenec 1957.
			var neighbour=Vector3(2107.15,0,444.4)
			neighbour.y=g.surface_height(neighbour)
			ray.from=neighbour+Vector3.UP*100
			ray.to=neighbour+Vector3.UP*.1
			var other=g.get_world_3d().direct_space_state.intersect_ray(ray)
			assert(not other.is_empty() and other.position.y>neighbour.y+1.)
	assert(probes==models.size())
	assert(await g.settle(Vector3.ZERO))
	for m in models:assert(not g.resident.has(m.id) and g.replacement_mask.get_pixel(int(m.slot),0).r<.5)
	print("PASS DOT103 ",probes," buildings and collisions, ",faces," triangles, ",images.size()," textures")
	g.queue_free();await process_frame;quit()
