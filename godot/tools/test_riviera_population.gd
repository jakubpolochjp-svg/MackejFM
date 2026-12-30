extends SceneTree
# Source-based vegetation and pedestrians; no invented vehicle loop.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	if game.dobranorth_population.ready:game.life.disable_population("dobranorth")
	if game.dobraeast_population.ready:game.life.disable_population("dobraeast")
	if game.wtop_population.ready:game.life.disable_population("wtop")
	if game.whigh_population.ready:game.life.disable_population("whigh")
	if game.wupper_population.ready:game.life.disable_population("wupper")
	if game.southgap_population.ready:game.life.disable_population("southgap")
	if game.scentral_population.ready:game.life.disable_population("scentral")
	# Keep this regression isolated from the independently tested new cross-seam loop.
	if game.reast_population.ready:game.life.disable_population("reast")
	var data=game.riviera_population
	assert(game.riviera_ready and game.riviera_buildings_ready and data.ready)
	assert(data.tree_rows.size()==212 and data.vehicle_routes.is_empty() and data.pedestrian_routes.size()==41)
	assert(game.life.population_zones.riviera.cars==0)
	var positions={}
	for row in data.tree_rows:
		var p=Vector2(row[0],row[1])-game.riviera.SOURCE_ORIGIN
		var cell=Vector2i((p/48.).floor())
		if not positions.has(cell):positions[cell]=[]
		positions[cell].append(p)
	var trunks=0
	var max_groups=0
	for cell in positions:
		var focus=Vector2(cell)*48.+Vector2(24,24)
		game.prioritize(Vector3(focus.x,0,focus.y))
		await physics_frame
		max_groups=maxi(max_groups,game.tree_bodies.size())
		assert(game.tree_bodies.has(cell))
		for p in positions[cell]:
			var y=game.ground(p.x,p.y)
			var body=game.tree_bodies[cell]
			var q=PhysicsRayQueryParameters3D.create(Vector3(p.x-.55,y+1.,p.y),Vector3(p.x+.55,y+1.,p.y),1)
			var hit=game.get_world_3d().direct_space_state.intersect_ray(q)
			assert(not hit.is_empty() and hit.collider==body,"trunk "+str(p))
			trunks+=1
	assert(trunks==212 and max_groups<=25)
	# Actual pedestrian movement and reversal on all source segments.
	var parked=Vector3(-10000,0,-10000)
	var checks=0
	var travel=0.
	var query=PhysicsShapeQueryParameters3D.new()
	var shape=CapsuleShape3D.new()
	shape.radius=.22
	shape.height=1.6
	query.shape=shape
	query.collision_mask=1
	for route in data.pedestrian_routes:
		game.life.spawn_person(route,5)
		var a=game.life.walkers.back()
		var old=a.root.position
		var before=old
		game.prioritize(old)
		await physics_frame
		for i in 45:
			game.life.move_person(a,1./60.,parked,parked)
			await physics_frame
			travel+=a.root.position.distance_to(old)
			old=a.root.position
		assert(a.root.position.distance_to(before)>.15)
		for index in range(0,route.size(),6):
			var p=route[index]
			game.prioritize(p)
			await physics_frame
			query.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*.85)
			for hit in game.get_world_3d().direct_space_state.intersect_shape(query,12):
				assert(not game.riviera_buildings.resident.values().has(hit.collider),"walker intersects footprint")
				assert(not game.tree_bodies.values().has(hit.collider),"walker intersects trunk")
			checks+=1
		a.at=route.size()-1.-.01
		a.direction=1
		a.wait=0.
		game.life.move_person(a,1./60.,parked,parked)
		assert(a.direction==-1 and a.wait>0. and a.root.position.distance_to(route[-1])<.01)
		game.life.walkers.pop_back()
		a.root.queue_free()
	var peak=0
	for route in [data.pedestrian_routes[3],data.pedestrian_routes[12],data.pedestrian_routes[24]]:
		var point=route[route.size()/2]
		game.prioritize(point)
		game.life.anchor=Vector3.INF
		for i in 300:
			game.life.tick(1./60.,point,point+Vector3(0,0,30),parked,parked,.4,false)
			await physics_frame
			assert(game.life.vehicles.is_empty() and game.life.walkers.size()<=9)
			peak=maxi(peak,game.life.walkers.size())
		game.life.tick(1./60.,point,point+Vector3(0,0,30),parked,parked,.4,true)
		assert(game.life.walkers.size()<=5)
	assert(peak>0 and travel>20.)
	game.disable_patch("riviera")
	assert(not game.life.population_zones.has("riviera"))
	for key in ["south","west","westnorth"]:assert(game.life.population_zones.has(key))
	for route in game.life.person_zones.values():assert(route!="riviera")
	print("PASS Riviera trees ",trunks," max groups ",max_groups,", 41 walking reversals, ",checks," shape checks, movement ",travel,"m, peak ",peak,", economy <=5, no invented car loops")
	quit()
