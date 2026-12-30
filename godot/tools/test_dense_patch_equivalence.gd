extends SceneTree
# All resident-eligible full-detail source meshes must be byte-equivalent
# to the original dictionary grid, including all actual external seams.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	var tiles=0
	var verts=0
	var triangles=0
	for entry in game.terrain_patches.values():
		var patch=entry.node
		var prior=patch.data_cache.duplicate()
		for key in patch.records:patch.data_cache[key]=patch.raw_tile(key)
		for key in patch.records:
			var data=patch.raw_tile(key)
			var slow=patch.mesh_for_tile(key,data,1,false).surface_get_arrays(0)
			var fast=patch.mesh_for_tile(key,data,1,true).surface_get_arrays(0)
			for kind in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
				assert(slow[kind]==fast[kind],entry.asset_id+" "+str(key)+" array "+str(kind))
			tiles+=1
			verts+=fast[Mesh.ARRAY_VERTEX].size()
			triangles+=fast[Mesh.ARRAY_INDEX].size()/3
		patch.data_cache=prior
		assert(patch.detail_cache.size()<=patch.DETAIL_CACHE_LIMIT)
	assert(tiles==544)
	print("PASS all ",tiles," dense terrain meshes, ",verts," vertices and ",triangles," triangles exactly equal original topology, normals and UV")
	quit()
