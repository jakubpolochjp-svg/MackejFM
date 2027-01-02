extends SceneTree

func _init():call_deferred("run")

func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	var cache=g.house_cache
	var restored=0
	for origin in [Vector3.ZERO,Vector3(-451,0,1147)]:
		for x in [0,64,128,192,128,64,0]:
			var p=origin+Vector3(x,0,0)
			g.quality(x==128)
			g.prioritize(p)
			var waiting={}
			for id in cache.entries:
				var body=cache.entries[id][0]
				assert(not body.is_inside_tree() and body.get_parent()==null)
				assert(not g.resident.has(id))
				assert(not PhysicsServer3D.body_get_space(body.get_rid()).is_valid())
				waiting[id]=body.get_instance_id()
			assert(cache.cost<=cache.MAX_COST and cache.entries.size()<=cache.MAX_COUNT)
			assert(await g.settle(p))
			await physics_frame
			for id in waiting:
				if not g.resident.has(id):continue
				var returned=g.resident[id]
				assert(returned.get_instance_id()==waiting[id])
				assert(PhysicsServer3D.body_get_space(returned.get_rid())==g.get_world_3d().space)
				assert(is_equal_approx(returned.get_child(0).lod_bias,.65 if g.economy and id!="BU.29274925" else 1.))
				restored+=1
	assert(restored>0)
	g.queue_free()
	await process_frame
	assert(cache.entries.is_empty() and cache.cost==0)
	print("PASS house cache ",restored," restored with physics, masks and detail")
	quit()
