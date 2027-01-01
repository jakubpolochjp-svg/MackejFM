extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var models=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rebuilt93.json"))
	var verified={}
	var sources={}
	for version in [94,95,96,97]:
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/dot%d.json"%version))
		for item in data:
			assert(not verified.has(item.id) and not sources.has(item.sha256))
			verified[item.id]=item
			sources[item.sha256]=true
			if version==97:
				assert(item.residual<.10 and item.roofIoU>.984)
				assert(item.foundationCover>.25)
				assert(item.glassClearance==null or item.glassClearance>.06)
	assert(verified.size()==157 and models.size()==157)
	var owners=JSON.parse_string(FileAccess.get_file_as_string("res://world/suburb_owners.fm"))
	owners.merge(JSON.parse_string(FileAccess.get_file_as_string("res://world/block_owners.fm")))
	var cells={}
	for k in owners:
		var b=k.split("_")
		for i in range(1,owners[k].size(),2):
			var slot=int(owners[k][i])
			if slot>=884 and slot<884+models.size():
				assert(not cells.has(slot))
				cells[slot]=Vector2i(int(b[1]),int(b[2]))
	var faces=0
	var images={}
	var probes=0
	for m in models:
		assert(m.dot and verified.has(m.id))
		var item=verified[m.id]
		assert(g.by_id[m.id][6]==item.modelId and m.slot==item.slot and m.triangles==item.faces)
		var slot=int(m.slot)
		var p=Vector3(m.roof[0],0,m.roof[1])
		if not g.resident.has(m.id) or (m.block.begins_with("suburb") and not g.east.live.has(cells[slot])) or p.distance_to(g.focus)>95:
			assert(await g.settle(p))
			await physics_frame
		assert(g.model_visible(m.id) and g.replacement_mask.get_pixel(slot,0).r>.5,m.id)
		var body=g.resident[m.id]
		assert(body.get_child_count()==1)
		var mesh=body.get_child(0).mesh
		assert(mesh.get_surface_count()==int(item.surfaces))
		for member in g.pair_members(m.id):
			assert(g.model_visible(member) and g.resident[member].visible,member)
		var n=0
		var textured=false
		for i in mesh.get_surface_count():
			n+=mesh.surface_get_array_index_len(i)/3
			var mat=mesh.surface_get_material(i)
			if mat.albedo_texture:
				textured=true
				images[mat.albedo_texture.get_instance_id()]=true
		assert(textured and n==int(m.triangles),m.id)
		faces+=n
		p.y=g.surface_height(p)
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*100,p+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if not hit.is_empty() and (hit.collider==g.east.live[cells[slot]] if m.block.begins_with("suburb") else hit.position.y>p.y+1.):probes+=1
		else:print("PROBE FAIL ",m.id)
	assert(probes==models.size())
	assert(await g.settle(Vector3.ZERO))
	for m in models:assert(not g.resident.has(m.id) and g.replacement_mask.get_pixel(int(m.slot),0).r<.5)
	print("PASS REBUILT93 ",probes," buildings and collisions, ",faces," triangles, ",images.size()," textures")
	g.queue_free();await process_frame;quit()
