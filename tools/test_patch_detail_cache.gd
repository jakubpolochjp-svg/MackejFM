extends SceneTree
# Isolated immutable mesh cache test and reproducible headless streaming CPU timing.
func _init():call_deferred("run")
func travel(patch,points,cached,fast=true):
	patch.follow(Vector2(9000,9000))
	patch.clear_detail_cache()
	patch.detail_cache_enabled=cached
	patch.detail_fast_enabled=fast
	patch.detail_hits=0
	patch.detail_misses=0
	var timers=[]
	for point in points:
		var start=Time.get_ticks_usec()
		assert(patch.follow(point))
		timers.append(Time.get_ticks_usec()-start)
		await physics_frame
		assert(patch.detail_cache.size()<=patch.DETAIL_CACHE_LIMIT)
		assert(patch.detail_order.size()==patch.detail_cache.size())
		assert(patch.resident.size()<=9)
	var hits=patch.detail_hits
	var misses=patch.detail_misses
	var total=0
	for t in timers:total+=t
	timers.sort()
	return {"ticks":timers.size(),"average_us":float(total)/timers.size(),"p95_us":timers[int(.95*timers.size())],"max_us":timers[-1],"hits":hits,"misses":misses}
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	var patch=game.wupper
	assert(game.wupper_ready)
	# Alternate neighbouring cells on the actual terrain. Cold/warm repeated
	# travel uses the same inputs and rebuilds all physics shapes identically.
	var points=[]
	for i in 12:
		points.append(Vector2(-1902,-130))
		points.append(Vector2(-1774,-130))
		points.append(Vector2(-1646,-130))
		points.append(Vector2(-1774,-130))
	# Reverse the order on a second pair to reduce one-off timing bias.
	var a=await travel(patch,points,false,false)
	var cold_fast_a=await travel(patch,points,false,true)
	var b=await travel(patch,points,true,true)
	var c=await travel(patch,points,true,true)
	var cold_fast_b=await travel(patch,points,false,true)
	var d=await travel(patch,points,false,false)
	assert(a.hits==0 and d.hits==0 and b.hits>50 and c.hits>50)
	assert(a.misses==b.misses+b.hits and c.hits==b.hits and d.misses==a.misses)
	# Cached vertex and normal arrays must exactly equal a fresh rebuild.
	for key in patch.detail_cache.keys():assert(false,"disabled timing unexpectedly retained cache")
	await travel(patch,points,true)
	for key in patch.detail_cache.keys():
		var old=patch.detail_cache[key].surface_get_arrays(0)
		var fresh=patch.mesh_for_tile(key,patch.raw_tile(key),1,false).surface_get_arrays(0)
		assert(old[Mesh.ARRAY_VERTEX]==fresh[Mesh.ARRAY_VERTEX])
		assert(old[Mesh.ARRAY_NORMAL]==fresh[Mesh.ARRAY_NORMAL])
		assert(old[Mesh.ARRAY_INDEX]==fresh[Mesh.ARRAY_INDEX])
		assert(old[Mesh.ARRAY_TEX_UV]==fresh[Mesh.ARRAY_TEX_UV])
	# Force a cached southern-edge tile, then remove its neighbour.
	var edge=Vector2i(1,7)
	var old=patch.detail_mesh(edge,patch.raw_tile(edge))
	assert(patch.detail_cache.has(edge))
	game.disable_patch("westnorth")
	assert(not patch.detail_cache.has(edge) and not patch.external_edges.has("south"))
	var fresh=patch.detail_mesh(edge,patch.raw_tile(edge))
	assert(old!=fresh)
	var arrays=fresh.surface_get_arrays(0)
	assert(arrays[Mesh.ARRAY_NORMAL]==patch.mesh_for_tile(edge,patch.raw_tile(edge),1,false).surface_get_arrays(0)[Mesh.ARRAY_NORMAL])
	game.disable_patch("wupper")
	assert(patch.detail_cache.is_empty())
	print("PASS detail mesh cache, exact vertices/normals/indexes and invalidation; uncached ",a," ",d," cold dense ",cold_fast_a," ",cold_fast_b," cached dense ",b," ",c)
	quit()
