extends SceneTree

func _init():call_deferred("run")

func run():
	var terrain=preload("res://terrain_stream.gd").new()
	root.add_child(terrain)
	terrain.initialize(Vector3.ZERO)
	terrain.flush_still()
	assert(terrain.offsets.size()==42)
	var total=0
	for i in 42:
		var array=terrain.read_tile(i)[0][0]
		var ix:PackedInt32Array=array[Mesh.ARRAY_INDEX]
		total+=ix.size()/3
		var used={}
		for j in ix:
			assert(j>=0 and j<129*97)
			used[j]=true
		for j in 129*97:
			if j%129 in [0,128] or j<129 or j>=96*129:assert(used.has(j))
	assert(total==924920)
	var original=terrain.instances[22].mesh
	assert(terrain.active.has(22))
	terrain.prioritize(Vector3(180,0,0),true)
	assert(terrain.recent.has(22))
	terrain.poll()
	terrain.prioritize(Vector3.ZERO,false)
	assert(terrain.instances[22].mesh==original)
	for point in [Vector3.ZERO,Vector3(660,0,-300),Vector3(280,0,-110),Vector3.ZERO]:
		terrain.prioritize(point,false)
		while not terrain.ready_for_view():
			terrain.poll()
			await process_frame
		assert(terrain.recent.size()<=terrain.CACHE_LIMIT)
		for i in 42:
			if terrain.active.has(i):assert(not terrain.recent.has(i))
			if terrain.distance_to_tile(i)<=terrain.radius:assert(terrain.active.has(i))
	print("PASS terrain streaming ",total)
	quit()
