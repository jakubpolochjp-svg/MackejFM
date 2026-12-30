extends SceneTree
# Compare exact broadphase candidate pairs against exhaustive search, including
# all twelve extension source files and multi-cell / negative edge cases.
func _init():call_deferred("run")
func brute(candidates:Dictionary,keys:Array):
	var result=PackedInt32Array()
	for i in keys.size():
		var a=candidates[keys[i]].bounds
		for j in range(i+1,keys.size()):
			if a.intersects(candidates[keys[j]].bounds):result.append(i);result.append(j)
	return result
func indexed(b,candidates:Dictionary,keys:Array):
	var result=PackedInt32Array()
	var bins=b.build_overlap_bins(candidates,keys)
	for i in keys.size():
		var a=candidates[keys[i]].bounds
		for j in b.overlap_indices(a,bins,i+1):
			if a.intersects(candidates[keys[j]].bounds):result.append(i);result.append(j)
	return result
func query_brute(candidates,keys,r):
	var result=[]
	for i in keys.size():
		if r.intersects(candidates[keys[i]].bounds):result.append(i)
	return result
func query_indexed(b,candidates,keys,bins,r):
	var result=[]
	for i in b.overlap_indices(r,bins):
		if r.intersects(candidates[keys[i]].bounds):result.append(i)
	return result
func digest(bytes:PackedByteArray):
	var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(bytes);return h.finish().hex_encode()
func run():
	var probe=load("res://south_buildings.gd").new()
	var old=not probe.has_method("build_overlap_bins")
	probe.free()
	var game=load("res://main.tscn").instantiate()
	var start=Time.get_ticks_usec()
	root.add_child(game)
	var initialization=Time.get_ticks_usec()-start
	await physics_frame
	game.busy=true
	var names=["south","west","westnorth","riviera","reast","scentral","southgap","wupper","whigh","wtop","dobraeast","dobranorth"]
	var dirs=["south14","west14","westnorth14","riviera14","rivieraeast14","southcentral14","southgap14","westupper14","westhigh14","westtop14","dobraeast14","dobranorth14"]
	var total=0;var pair_count=0;var boundary_count=0;var brute_us=0;var index_us=0
	var result={}
	for k in names.size():
		var b=game.get(names[k]+"_buildings")
		assert(game.get(names[k]+"_buildings_ready"))
		var doc=JSON.parse_string(FileAccess.get_file_as_string("res://world/patches/"+dirs[k]+"/buildings/footprints.json"))
		var scale=.1 if doc.schema==1 else .01
		var candidates={}
		for row in doc.rows:
			var poly=b.local_ring(row[2],scale)
			var bounds=Rect2(poly[0],Vector2.ZERO)
			for p in poly:bounds=bounds.expand(p)
			candidates[row[0]]={"bounds":bounds}
		var keys=candidates.keys()
		if not old:
			for rep in 3:
				start=Time.get_ticks_usec();var expected=brute(candidates,keys);brute_us+=Time.get_ticks_usec()-start
				start=Time.get_ticks_usec();var got=indexed(b,candidates,keys);index_us+=Time.get_ticks_usec()-start
				assert(expected==got,names[k])
				if rep==0:pair_count+=expected.size()/2
			var bins=b.build_overlap_bins(candidates,keys)
			for row in doc.get("innerBoundaryOwners",[]):
				var poly=b.local_ring(row[1],scale);var bounds=Rect2(poly[0],Vector2.ZERO)
				for p in poly:bounds=bounds.expand(p)
				assert(query_brute(candidates,keys,bounds)==query_indexed(b,candidates,keys,bins,bounds))
				boundary_count+=1
		var mesh_hashes={}
		for key in b.views:
			mesh_hashes[str(key)]=digest(var_to_bytes(b.views[key].mesh.surface_get_arrays(0)))
		result[names[k]]={"records":digest(var_to_bytes(b.records)),"held":b.held,"meshes":mesh_hashes,"triangles":b.total_triangles}
		total+=b.records.size()
	if not old:
		var b=game.south_buildings
		var candidates={}
		# Edge-touching, overlapping, degenerate, negative and large boxes.
		for i in 250:
			var pos=Vector2((i*37)%384-192,(i*71)%384-192)
			var size=Vector2((i*3)%90,(i*5)%100)
			candidates[str(i)]={"bounds":Rect2(pos,size)}
		candidates["edge1"]={"bounds":Rect2(-64,-64,32,32)}
		candidates["edge2"]={"bounds":Rect2(-32,-32,32,32)}
		candidates["edge3"]={"bounds":Rect2(-32.01,-32.01,.02,.02)}
		candidates["large"]={"bounds":Rect2(-160,-160,320,320)}
		assert(brute(candidates,candidates.keys())==indexed(b,candidates,candidates.keys()))
	var path=OS.get_environment("OVERLAP_TRACE")
	if not path.is_empty():
		var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(result));f.close()
	print("PASS buildings ",total," startup_ms ",initialization/1000.," exact source candidate pairs ",pair_count," boundary queries ",boundary_count," exhaustive_us ",brute_us," indexed_us ",index_us," (3 repeats)")
	game.queue_free();await process_frame;quit()
