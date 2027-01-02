extends SceneTree

func _init():
	call_deferred("run")

func run():
	var terrain=preload("res://terrain_stream.gd").new()
	root.add_child(terrain)
	terrain.initialize(Vector3.ZERO)
	terrain.flush_still()
	for low in [true,false]:
		var times=[]
		var count=0
		var faces=0
		for lap in 5:
			for x in [0,64,128,192,256,192,128,64]:
				var start=Time.get_ticks_usec()
				terrain.prioritize(Vector3(x,0,0),low)
				var loads=terrain.requests.size()
				terrain.flush_still()
				if lap==0:continue
				times.append(Time.get_ticks_usec()-start)
				count+=loads
				for i in terrain.instances.size():
					var d=terrain.distance_to_tile(i)
					if d<=terrain.radius:assert(terrain.active.has(i))
					if d>terrain.radius+terrain.MARGIN:assert(not terrain.active.has(i))
					if terrain.active.has(i):faces+=terrain.instances[i].mesh.surface_get_array_index_len(0)/3
		times.sort()
		print("low=",low," loads=",count," faces=",faces," us=",times.reduce(func(a,b):return a+b)," p95=",times[30])
	print("PASS terrain loop")
	quit()
