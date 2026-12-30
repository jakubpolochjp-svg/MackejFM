extends SceneTree
# Actual city extension, union/map through the new west seam, normal player.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.south_ready and game.west_ready)
	assert(game.terrain_patches.size()>=2 and game.district.extensions.size()==game.terrain_patches.size())
	assert(game.district.map_rect==Rect2(-2094,-1808,8448 if game.dobraeast_ready or game.dobranorth_ready else 7424,4608))
	assert(absf(game.district.map_scale-448./(8448. if game.dobraeast_ready or game.dobranorth_ready else 7424.))<.00001)
	assert(game.district.project(Vector3(-2094,0,-1808))==Vector2(16,62))
	assert(game.playable(Vector3(-1150,0,1800)))
	assert(game.playable(Vector3(-1069,0,1800)))
	assert(game.playable(Vector3(-1066,0,1800)))
	assert(game.playable(Vector3(-1500,0,450))==game.wupper_ready)
	assert(not game.playable(Vector3(-2091,0,1800)))
	assert(not game.playable(Vector3(-1500,0,2030)))
	assert(game.playable(Vector3(4662,0,2050)))
	# Every exact old/west seam sample; no offset or clamp into old map.
	for z in range(1264,2033,2):
		assert(absf(game.ground(-1070,z)-game.west.sample_height(Vector2(-1070,z)))<.000001)
	# Map action M -> Z on the known public residential source row.
	game.busy=false
	game.district.show()
	var event=InputEventKey.new()
	event.physical_keycode=KEY_Z
	event.pressed=true
	game._unhandled_input(event)
	game.busy=true
	assert(game.driving and not game.district.visible)
	var start=game.car.position
	assert(start.x< -1070 and game.west.resident.size()>0)
	for i in 90:
		game.stream(game.car.position)
		game.motion(1./60.,1.,0.,false,false)
		await physics_frame
	assert(game.car.position.distance_to(start)>2. and game.car.is_on_floor())
	# Walk along a real source road across the east seam (same row).
	game.reset()
	var point=Vector2(-1082.,1939.9)
	var goal=Vector2(-1053.,1948.)
	game.player.position=game.on_floor(Vector3(point.x,0,point.y))
	var dir=(goal-point).normalized()
	game.heading=atan2(-dir.x,-dir.y)
	game.prioritize(game.player.position)
	for i in 420:
		game.stream(game.player.position)
		game.motion(1./60.,1.,0.,false,true)
		await physics_frame
		if game.player.position.x> -1057.:break
	assert(game.player.position.x> -1057. and game.player.is_on_floor(),"west seam walk "+str(game.player.position))
	game.heading+=PI
	for i in 420:
		game.stream(game.player.position)
		game.motion(1./60.,1.,0.,false,true)
		await physics_frame
		if game.player.position.x< -1080.:break
	assert(game.player.position.x< -1080. and game.player.is_on_floor())
	game.reset()
	assert(game.west.resident.is_empty() and game.south.resident.is_empty())
	print("PASS two extension registry, union, map scale, M-Z start, drive and west pedestrian seam")
	quit()
