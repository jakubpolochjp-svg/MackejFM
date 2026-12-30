extends SceneTree
# Diagnostic continuous travel, not a road/autopilot. Tests just terrain mesh
# readiness and keeps physical collision creation exclusively in follow().
func _init():call_deferred("run")
func traverse(patch,points,prefetch):
	patch.follow(Vector2(9000,9000))
	patch.clear_detail_cache()
	patch.detail_hits=0
	patch.detail_misses=0
	var first=points[0]
	assert(patch.follow(first))
	var timers=[]
	var activations=[]
	var prepared=0
	var counts={}
	for i in range(1,points.size()):
		var p=points[i]
		var ahead=p+(p-points[i-1]).normalized()*48.
		var old_cell=patch.last_cell
		var cell=patch.cell_for(p)
		var start=Time.get_ticks_usec()
		var old_count=patch.resident.size()
		if prefetch and old_cell==cell:
			if patch.prefetch_detail(ahead):prepared+=1
			assert(patch.resident.size()==old_count and patch.last_cell==old_cell)
		assert(patch.follow(p))
		var elapsed=Time.get_ticks_usec()-start
		if old_cell!=cell:activations.append(elapsed)
		timers.append(elapsed)
		await physics_frame
		assert(patch.detail_cache.size()<=12 and patch.resident.size()<=9)
		var actual=patch.resident.get(cell)
		assert(actual!=null and actual.has_node("Surface"))
		counts[cell]=actual.get_node("Surface").mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size()
	activations.sort()
	timers.sort()
	var subtotal=0.
	for t in timers:subtotal+=t
	return {"samples":timers.size(),"avg_us":subtotal/timers.size(),"p95_us":timers[int(timers.size()*.95)],"max_us":timers[-1],"activation_count":activations.size(),"activation_max_us":activations[-1],"activation_p95_us":activations[int(activations.size()*.95)],"prepared":prepared,"misses":patch.detail_misses,"hits":patch.detail_hits}
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	var patch=game.wupper
	assert(game.wupper_ready)
	var points=[]
	# Travel 960 m continuously at 2 m position steps on the actual source
	# terrain, matching the same activation sequence in both runs.
	for x in range(-2060,-1100,2):points.append(Vector2(x,100.))
	var a=await traverse(patch,points,false)
	var b=await traverse(patch,points,true)
	var c=await traverse(patch,points,true)
	var d=await traverse(patch,points,false)
	assert(b.prepared>0 and c.prepared==b.prepared)
	assert(a.activation_count==b.activation_count and c.activation_count==d.activation_count)
	assert(b.hits>a.hits and c.hits>d.hits)
	print("PASS bounded prefetch, no preloaded colliders; baseline ",a," ",d," prefetched ",b," ",c)
	quit()
