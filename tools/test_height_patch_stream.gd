extends SceneTree
# Load experimental height tiles near a moving observer. No render claim.
func _init():call_deferred("run")
func run():
	var dir=""
	var bad_dir=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--patch-dir="):dir=arg.get_slice("=",1)
		if arg.begins_with("--bad-patch-dir="):bad_dir=arg.get_slice("=",1)
	if dir.is_empty():
		push_error("Missing --patch-dir")
		quit(2)
		return
	var patch=preload("res://height_patch.gd").new()
	root.add_child(patch)
	assert(patch.initialize(dir))
	assert(patch.records.size()==64)
	var count=0
	var max_error=0.
	var max_resident=0
	# Visit every tile centre in a deterministic serpentine traversal.
	for z in 8:
		for col in 8:
			var x=col if z%2==0 else 7-col
			var world=Vector2(5160+128*x+64-1110,3102+96*z+48-1070)
			assert(patch.follow(world))
			await physics_frame
			await physics_frame
			assert(patch.resident.size()<=9 and patch.data_cache.size()==patch.resident.size())
			max_resident=maxi(max_resident,patch.resident.size())
			var height=patch.sample_height(world)
			assert(height!=null)
			var ray=PhysicsRayQueryParameters3D.create(Vector3(world.x,height+10,world.y),Vector3(world.x,height-10,world.y),1)
			var hit=root.world_3d.direct_space_state.intersect_ray(ray)
			assert(not hit.is_empty())
			max_error=maxf(max_error,absf(hit.position.y-height))
			assert(absf(hit.position.y-height)<.025)
			count+=1
	assert(patch.sample_height(Vector2(5160-1110,3102-1070))!=null)
	assert(patch.sample_height(Vector2(6184-1110,3870-1070))!=null)
	assert(patch.sample_height(Vector2(5159-1110,3102-1070))==null)
	assert(patch.follow(Vector2(9000,9000)))
	await physics_frame
	assert(patch.resident.is_empty() and patch.data_cache.is_empty())
	if not bad_dir.is_empty():
		var corrupt=preload("res://height_patch.gd").new()
		root.add_child(corrupt)
		assert(corrupt.initialize(bad_dir))
		assert(not corrupt.follow(Vector2(5160+64-1110,3102+48-1070)))
		assert(corrupt.resident.is_empty() and corrupt.data_cache.is_empty())
		print("PASS bad tile rejected before installing collision; expected checksum error above")
	print("PASS streamed patch ",count," tile centres, max resident ",max_resident,", max height error ",max_error,"m")
	quit()
