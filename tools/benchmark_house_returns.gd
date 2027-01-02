extends SceneTree

func _init():call_deferred("run")

func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	for origin in [Vector3.ZERO,Vector3(-451,0,1147)]:
		var times=[]
		var count=0
		var signature=0
		for lap in 3:
			for x in [0,64,128,192,128,64]:
				var p=origin+Vector3(x,0,0)
				var before=Time.get_ticks_usec()
				g.prioritize(p)
				var selection=Time.get_ticks_usec()-before
				g.terrain.flush_still()
				while not g.east.todo.is_empty():g.east.poll()
				var start=Time.get_ticks_usec()
				for row in g.queue:
					if g.has_method("load_house_now"):g.load_house_now(row)
					else:g.attach_house(row,g.decode_house(row))
				if lap:
					times.append(Time.get_ticks_usec()-start+selection)
					count+=g.queue.size()
				g.queue.clear()
				g.flush_mask()
				var ids=g.resident.keys()
				ids.sort()
				for id in ids:
					var house=g.resident[id]
					var facade=house.get_child(0)
					var row=g.by_id[id]
					assert(house.is_inside_tree() and house.visible==g.model_visible(id))
					if row.size()>=8:assert((g.replacement_mask.get_pixel(int(row[7]),0).r>.5)==house.visible)
					signature=hash([signature,id,house.position,house.visible,house.get_child_count(),facade.mesh.get_surface_count(),facade.get_child_count(),house.get_shape_owners().size()])
				await process_frame
		times.sort()
		print("RETURN ",origin," loads ",count," usec ",times.reduce(func(a,b):return a+b)," peak ",times[-1]," signature ",signature)
		if g.has_method("load_house_now"):print("hits ",g.house_cache.hits," cost ",g.house_cache.cost)
	g.queue_free()
	await process_frame
	print("PASS house returns")
	quit()
