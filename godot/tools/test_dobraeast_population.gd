extends SceneTree
# Pure vegetation bundle, no fabricated vehicle/pedestrian paths.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	if game.dobranorth_population.ready:game.life.disable_population("dobranorth")
	var data=game.dobraeast_population
	assert(game.dobraeast_ready and game.dobraeast_buildings_ready and data.ready)
	assert(data.tree_rows.size()==428 and data.vehicle_routes.is_empty() and data.pedestrian_routes.is_empty())
	assert(game.life.population_zones.dobraeast.cars==0 and game.life.population_zones.dobraeast.people==0)
	var pos={}
	for row in data.tree_rows:
		var p=Vector2(row[0],row[1])-game.dobraeast.SOURCE_ORIGIN
		var cell=Vector2i((p/48.).floor())
		if not pos.has(cell):pos[cell]=[]
		pos[cell].append(p)
	var trunks=0
	var max_groups=0
	for cell in pos:
		var focus=Vector2(cell)*48.+Vector2(24,24)
		game.prioritize(Vector3(focus.x,0,focus.y))
		await physics_frame
		max_groups=maxi(max_groups,game.tree_bodies.size())
		assert(game.tree_bodies.has(cell))
		for p in pos[cell]:
			var y=game.ground(p.x,p.y)
			var body=game.tree_bodies[cell]
			var q=PhysicsRayQueryParameters3D.create(Vector3(p.x-.55,y+1.,p.y),Vector3(p.x+.55,y+1.,p.y),1)
			var hit=game.get_world_3d().direct_space_state.intersect_ray(q)
			assert(not hit.is_empty() and hit.collider==body,"trunk "+str(p))
			trunks+=1
	assert(trunks==428 and max_groups<=25)
	# New pure vegetation zone must not attract unrelated agents from
	# neighboring old base cells, while the other zones remain active.
	var point=Vector3(5710,0,142)
	point.y=game.ground(point.x,point.z)
	game.prioritize(point)
	var parked=Vector3(-10000,0,-10000)
	for i in 300:
		game.life.tick(1./60.,point,point+Vector3(0,0,30),parked,parked,.4,false)
		await physics_frame
		assert(game.life.vehicles.is_empty() and game.life.walkers.is_empty())
	game.disable_patch("dobraeast")
	assert(not game.life.population_zones.has("dobraeast"))
	for key in ["south","west","westnorth","riviera","reast","scentral","southgap","wupper","whigh","wtop"]:assert(game.life.population_zones.has(key))
	print("PASS Dobra east ",trunks," source trunks, max ",max_groups," groups; no invented pedestrian or vehicle paths")
	quit()
