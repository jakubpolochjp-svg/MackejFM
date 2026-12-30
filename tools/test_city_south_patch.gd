extends SceneTree
# Exercise actual city physics at a vehicle seam and a pedestrian path, not a standalone
# patch. The dummy display cannot certify a graphical or Windows run.
func _init():call_deferred("run")
func step(game,throttle,run=false):
	var p=game.car.position if game.driving else game.player.position
	game.stream(p)
	game.motion(1./60.,throttle,0.,false,run)
	await physics_frame
func place(game,x,z,use_car):
	game.reset()
	game.driving=use_car
	game.player.visible=not use_car
	game.player.collision_layer=0 if use_car else 1
	game.player.collision_mask=0 if use_car else 3
	var body=game.car if use_car else game.player
	body.position=Vector3(x,game.ground(x,z)+.2,z)
	body.velocity=Vector3.ZERO
	game.heading=PI
	if use_car:body.rotation.y=PI
	game.prioritize(body.position)
	for i in 45:await step(game,0.)
	assert(body.is_on_floor(),"initial contact "+str(body.position))
	return body
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.south_ready)
	assert(game.district.patch_atlas!=null)
	assert(game.district.project(Vector3(4050,0,2032)).distance_to(game.district.project(Vector3(-1070,0,-1808))+Vector2(5120,3840)*game.district.map_scale)<.1)
	assert(game.playable(Vector3(4662,0,2050)))
	assert(game.playable(Vector3(4000,0,2050))==game.southgap_ready)
	assert(not game.playable(Vector3(5200,0,2400)))
	assert(not game.playable(Vector3(4662,0,2798)))
	assert(game.south.resident.is_empty())
	assert(game.south.distant.size()==64)
	for visual in game.south.distant.values():
		assert(visual.visible and visual.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size()<500)
	var max_resident=0
	var max_error=0.
	for x in [4662.]:
		var old=game.east.height(x,2032.)
		assert(absf(old-game.ground(x,2032.))<.01)
		assert(game.south.surface_at(Vector2(x,2032.)).g>=.5)
		var walk=await place(game,x,2020.,false)
		var begin=walk.position
		for i in 420:
			await step(game,1.,true)
			max_resident=maxi(max_resident,game.south.resident.size())
			if walk.position.z>2050.:break
		assert(walk.position.z>2050. and walk.is_on_floor(),"walk across "+str(walk.position))
		assert(walk.position.distance_to(begin)<40.)
		game.heading=0.
		for i in 420:
			await step(game,1.,true)
			if walk.position.z<2022.:break
		assert(walk.position.z<2022. and walk.is_on_floor(),"walk return "+str(walk.position))
		var car=await place(game,x,2018.,true)
		for i in 300:
			await step(game,1.)
			max_resident=maxi(max_resident,game.south.resident.size())
			if car.position.z>2050.:break
		assert(car.position.z>2050. and car.is_on_floor(),"drive across "+str(car.position))
		var at=car.position
		var ray=PhysicsRayQueryParameters3D.create(at+Vector3.UP*2.,at+Vector3.DOWN*2.,1,[car.get_rid()])
		var hit=game.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not hit.is_empty())
		max_error=maxf(max_error,absf(hit.position.y-game.surface_height(at)))
		game.speed=0.
		car.velocity=Vector3.ZERO
		car.rotation.y=0.
		game.heading=0.
		for i in 300:
			await step(game,1.)
			if car.position.z<2022.:break
		assert(car.position.z<2022. and car.is_on_floor(),"drive return "+str(car.position))
		print("PASS seam at x=",x," pedestrian and car round trip")
	# The second service spur ends right at the boundary. Follow the
	# mapped adjacent pedestrian path 69434628 instead of driving off-road
	# into a newly present building. Start at its old-side bend.
	var foot=await place(game,5021.35,2029.45,false)
	var a=Vector2(5021.35,2029.45)
	var b=Vector2(4989.77,2042.75)
	var direction=(b-a).normalized()
	game.heading=atan2(-direction.x,-direction.y)
	for i in 400:
		await step(game,1.,true)
		if foot.position.z>2040.:break
	assert(foot.position.z>2040. and foot.is_on_floor(),"path across "+str(foot.position))
	game.heading+=PI
	for i in 400:
		await step(game,1.,true)
		if foot.position.z<2030.:break
	assert(foot.position.z<2030. and foot.is_on_floor(),"path return "+str(foot.position))
	print("PASS mapped pedestrian path seam 69434628")
	# Actual water mask routing for old and new areas.
	var water_count=0
	for z in range(2032,2500,17):
		for x in range(4050,5074,17):
			var p=Vector3(x,0,z)
			var wet=game.south.is_water(Vector2(x,z))
			assert(wet==game.wet_at(p))
			if wet:water_count+=1
	assert(water_count>0)
	assert(max_resident<=9 and max_resident>0 and max_error<.1)
	for key in game.south.distant:
		assert(game.south.distant[key].visible!=game.south.resident.has(key))
	# Walk toward an unfinished edge: must stop, not teleport or fall.
	var edge=await place(game,4100.,2794.,false)
	for i in 180:await step(game,1.,true)
	assert(edge.position.z<=2795. and edge.position.z>2794. and edge.is_on_floor(),"edge guard "+str(edge.position))
	game.reset()
	assert(game.south.resident.is_empty())
	print("PASS city extension union, map, water ",water_count," samples, max resident ",max_resident," seam ray error ",max_error)
	quit()
