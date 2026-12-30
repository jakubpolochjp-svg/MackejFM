extends SceneTree
# Test actual source candidates, runtime trees/colliders and NPC routes
# through the same city/life code. No assertion about real PC FPS or timetable.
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
	var data=game.reast_population
	assert(game.reast_ready and game.reast_buildings_ready and data.ready)
	assert(data.tree_rows.size()==73 and data.vehicle_routes.size()==1 and data.pedestrian_routes.size()==4)
	assert(game.life.lanes.size()==242+1+game.south_population.vehicle_routes.size()+game.west_population.vehicle_routes.size()+game.westnorth_population.vehicle_routes.size())
	assert(game.life.paths.size()==2152+4+game.south_population.pedestrian_routes.size()+game.west_population.pedestrian_routes.size()+game.westnorth_population.pedestrian_routes.size()+game.riviera_population.pedestrian_routes.size())
	var crosses=false
	var first=data.vehicle_routes[0][0]
	for p in data.vehicle_routes[0]:
		if (p.x>1490.)!=(first.x>1490.):crosses=true
	assert(crosses)
	var positions={}
	for row in data.tree_rows:
		var p=Vector2(row[0],row[1])-game.reast.SOURCE_ORIGIN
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
	assert(trunks==73 and max_groups<=25)
	# Isolated full vehicle loops with the real NPC motion and braking.
	# Check the translated vehicle shell against streamed tree/building colliders.
	var query=PhysicsShapeQueryParameters3D.new()
	var shape=BoxShape3D.new()
	shape.size=Vector3(1.81,1.05,4.2)
	query.shape=shape
	query.collision_mask=1
	var parked=Vector3(-10000,0,-10000)
	var checks=0
	var loop_progress=0.
	var seen_west=false
	var seen_wn=false
	var max_step=0.
	var ticks=0
	var trace=[]
	for route in data.vehicle_routes:
		game.life.spawn_car(route,5)
		var a=game.life.vehicles[0]
		var progress=0.
		var old=a.at
		var last=a.root.position
		var place=last
		game.prioritize(place)
		await physics_frame
		var samples=[]
		for i in range(route.size()*20):
			if place.distance_squared_to(a.root.position)>36.:
				game.prioritize(a.root.position)
				place=a.root.position
			game.life.focus=a.root.position
			game.life.move_car(a,1./60.,parked,parked,parked)
			await physics_frame
			var delta=fposmod(a.at-old,route.size())
			assert(delta<.25)
			progress+=delta
			old=a.at
			max_step=maxf(max_step,a.root.position.distance_to(last))
			last=a.root.position
			if last.x>1490.:seen_west=true
			if last.x<1490.:seen_wn=true
			ticks+=1
			if i%12==0:
				query.transform=a.root.global_transform
				query.transform.origin+=Vector3.UP*.75
				for hit in game.get_world_3d().direct_space_state.intersect_shape(query,24):
					assert(not (game.riviera_buildings.resident.values().has(hit.collider) or game.reast_buildings.resident.values().has(hit.collider)),"NPC intersects building")
					assert(not game.tree_bodies.values().has(hit.collider),"NPC intersects tree")
				checks+=1
				samples.append([a.root.position.x,a.root.position.y,a.root.position.z])
			if progress>=route.size():break
		assert(progress>=route.size(),"NPC loop did not finish")
		trace.append(samples)
		loop_progress+=progress
		game.life.vehicles.erase(a)
		game.life.remove_child(a.root)
		game.life.pool.append(a)
	# Real shared population spawn around the new routes; normal/economy budgets.
	var peak_cars=0
	var peak_people=0
	var traffic_move=0.
	var foot_move=0.
	var west_point=Vector3.INF
	var east_point=Vector3.INF
	for point in data.vehicle_routes[0]:
		if point.x<1450.:west_point=point
		if point.x>1530.:east_point=point
	assert(west_point.is_finite() and east_point.is_finite())
	for point in [west_point,east_point,data.pedestrian_routes[3][data.pedestrian_routes[3].size()/2]]:
		game.prioritize(point)
		game.life.anchor=Vector3.INF
		for i in 300:
			game.life.tick(1./60.,point,point+Vector3(0,0,30),parked,parked,.4,false)
			await physics_frame
			peak_cars=maxi(peak_cars,game.life.vehicles.size())
			peak_people=maxi(peak_people,game.life.walkers.size())
			for a in game.life.vehicles:
				if game.reast.contains(Vector2(a.root.position.x,a.root.position.z)) or game.riviera.contains(Vector2(a.root.position.x,a.root.position.z)):
					traffic_move+=a.speed/60.
			for a in game.life.walkers:
				if game.reast.contains(Vector2(a.root.position.x,a.root.position.z)):foot_move+=a.cruise/60.
			assert(game.life.vehicles.size()<=2 and game.life.walkers.size()<=9)
			var by_route={}
			for a in game.life.vehicles:
				if game.life.car_zones.get(a.route_index,"")=="reast":
					by_route[a.route_index]=by_route.get(a.route_index,0)+1
			for count in by_route.values():assert(count<=2)
		if point==west_point or point==east_point:assert(game.life.vehicles.size()>0,"crossing route population dropped")
		game.life.tick(1./60.,point,point+Vector3(0,0,30),parked,parked,.4,true)
		assert(game.life.vehicles.size()<=1 and game.life.walkers.size()<=5)
	assert(peak_cars>0 and peak_people>0 and traffic_move>0. and foot_move>0.)
	assert(seen_west and seen_wn)
	# Real walker follows each path endpoint and reverses without wrapping.
	for route in data.pedestrian_routes:
		game.life.spawn_person(route,route.size()-3)
		var a=game.life.walkers.back()
		a.at=route.size()-1.-.01
		a.direction=1
		a.wait=0.
		game.life.move_person(a,1./60.,parked,parked)
		assert(a.direction==-1 and a.wait>0. and a.root.position.distance_to(route[-1])<.01)
		game.life.walkers.pop_back()
		a.root.queue_free()
	# The optional extension can be disabled cleanly after a storage failure,
	# preserving both original indexes and removing its active NPCs.
	game.disable_patch("riviera")
	assert(game.reast_ready)
	assert(not game.life.population_zones.has("riviera") and not game.life.population_zones.has("reast"))
	for key in ["south","west","westnorth"]:assert(game.life.population_zones.has(key))
	for k in game.life.car_zones.values():assert(k!="reast")
	for k in game.life.person_zones.values():assert(k!="reast" and k!="riviera")
	if OS.get_environment("REAST_LIFE_TRACE")!="":
		var out=FileAccess.open(OS.get_environment("REAST_LIFE_TRACE"),FileAccess.WRITE)
		out.store_string(JSON.stringify({"vehicleLoops":trace,"trunks":trunks,"peakCars":peak_cars,"peakPeople":peak_people,"loopProgress":loop_progress,"checks":checks,"ticks":ticks}));out.close()
	print("PASS reast vegetation ",trunks," trunks, peak tree groups ",max_groups,"; NPC loops ",loop_progress,"m, ",checks," shape checks, max tick movement ",max_step,"; live peak cars ",peak_cars," walkers ",peak_people,"; economy caps")
	quit()
