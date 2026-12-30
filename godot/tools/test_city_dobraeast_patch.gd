extends SceneTree
# Eastern extension near Dobrá. Verify the actual mapped service-road join.
func _init():call_deferred("run")
func step(game):
	game.stream(game.player.position)
	game.motion(1./60.,1.,0.,false,true)
	await physics_frame
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.dobraeast_ready and game.dobraeast_buildings_ready)
	assert(game.district.map_rect==Rect2(-2094,-1808,8448,4608))
	assert(game.terrain_patches.dobraeast.connections.west=="base")
	assert(game.playable(Vector3(5700,0,142)))
	assert(not game.playable(Vector3(6500,0,142)))
	for z in range(-272,497,2):
		var p=Vector2(5330,z)
		assert(game.dobraeast.sample_height(p)==game.east.samples[int((z+1808)/2)*3201+3200])
	var rays=0
	var max_err=0.
	var max_live=0
	for i in 8:
		var p=Vector2(5330,-272+i*96+48)
		game.prioritize(Vector3(p.x,0,p.y))
		await physics_frame
		max_live=maxi(max_live,game.dobraeast.resident.size())
		for offset in [-2.,0.,2.]:
			var q=p+Vector2(offset,0)
			var h=game.surface_height(Vector3(q.x,0,q.y))
			var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x,h+.05,q.y),Vector3(q.x,h-.05,q.y),1))
			assert(not hit.is_empty(),"seam ray "+str(q))
			max_err=maxf(max_err,absf(hit.position.y-h));rays+=1
	assert(rays==24 and max_err<.025 and max_live<=9)
	game.reset()
	var a=Vector2(5340.9413,-160.5305)
	var b=Vector2(5318.7418,-151.4282)
	var d=(b-a).normalized()
	game.player.position=game.on_floor(Vector3(a.x,0,a.y))
	game.heading=atan2(-d.x,-d.y)
	game.prioritize(game.player.position)
	for i in 420:
		await step(game)
		if game.player.position.x<5320.:break
	assert(game.player.position.x<5320. and game.player.is_on_floor())
	game.heading+=PI
	for i in 420:
		await step(game)
		if game.player.position.x>5340.:break
	assert(game.player.position.x>5340. and game.player.is_on_floor())
	game.reset()
	game.disable_patch("dobraeast")
	assert(not game.dobraeast_ready and not game.district.dobraeast_available)
	assert(not game.playable(Vector3(5700,0,142)))
	assert(game.district.map_rect==Rect2(-2094,-1808,8448 if game.dobranorth_ready else 7424,4608))
	print("PASS Dobra east 385 exact seam samples, ",rays," collision rays error ",max_err," max resident ",max_live,", service path round trip, map bounds and defensive removal")
	quit()
