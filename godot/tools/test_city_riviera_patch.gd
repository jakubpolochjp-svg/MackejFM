extends SceneTree
# Confirm exact old/new seam, supported world union and defensive removal.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.riviera_ready and game.riviera_buildings_ready)
	assert(game.terrain_patches.size()>=4 and game.district.extensions.size()==game.terrain_patches.size())
	assert(game.terrain_patches.riviera.connections.north=="base")
	assert(game.playable(Vector3(820,0,2080)))
	assert(game.playable(Vector3(1500,0,2080))==game.reast_ready)
	assert(not game.playable(Vector3(820,0,2798)))
	for x in range(466,1491,2):
		var p=Vector2(x,2032)
		assert(game.riviera.sample_height(p)==game.east.samples[1920*3201+(x+1070)/2])
	var rays=0
	var max_err=0.
	var max_live=0
	for i in 8:
		var p=Vector2(466+i*128+64,2032)
		game.prioritize(Vector3(p.x,0,p.y))
		await physics_frame
		max_live=maxi(max_live,game.riviera.resident.size())
		for offset in [-2.,0.,2.]:
			var q=p+Vector2(0,offset)
			var h=game.surface_height(Vector3(q.x,0,q.y))
			var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x,h+.05,q.y),Vector3(q.x,h-.05,q.y),1))
			assert(not hit.is_empty(),"seam ray "+str(q))
			max_err=maxf(max_err,absf(hit.position.y-h));rays+=1
	assert(rays==24 and max_err<.025 and max_live<=9)
	var water=0
	for z in range(2034,2798,9):
		for x in range(468,1488,9):
			var p=Vector3(x,0,z)
			var wet=game.riviera.surface_at(Vector2(x,z)).r>.9
			if wet:
				assert(game.wet_at(p));water+=1
	assert(water>50)
	game.reset()
	game.disable_patch("riviera")
	assert(not game.riviera_ready and not game.district.riviera_available)
	assert(not game.playable(Vector3(820,0,2080)))
	assert(game.terrain_patches.size()==(4 if game.reast_ready else 3)+(1 if game.scentral_ready else 0)+(1 if game.southgap_ready else 0)+(1 if game.wupper_ready else 0)+(1 if game.whigh_ready else 0)+(1 if game.wtop_ready else 0)+(1 if game.dobraeast_ready else 0)+(1 if game.dobranorth_ready else 0) and game.district.extensions.size()==game.terrain_patches.size())
	assert(game.riviera.resident.is_empty() and game.riviera_buildings.resident.is_empty())
	print("PASS Riviera 513 exact samples, ",rays," seam rays, error ",max_err," max resident ",max_live,", ",water," water samples, safe removal")
	quit()
