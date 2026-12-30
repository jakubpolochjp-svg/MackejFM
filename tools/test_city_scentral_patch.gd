extends SceneTree
# Confirm actual dual seam mesh/collision and independent fallback.
func _init():call_deferred("run")
func normals(patch,east):
	var out={}
	for z in 8:
		var mesh=patch.distant[Vector2i(7 if east else 0,z)].mesh.surface_get_arrays(0)
		var points=mesh[Mesh.ARRAY_VERTEX]
		var n=mesh[Mesh.ARRAY_NORMAL]
		for i in points.size():
			var p=points[i]
			if p.x!=(64. if east else -64.):continue
			var key=z*48+int((p.z+48.)/2.)
			var value=Vector4(p.y,n[i].x,n[i].y,n[i].z)
			if out.has(key):assert(out[key]==value)
			out[key]=value
	return out
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.scentral_ready and game.scentral_buildings_ready and game.reast_ready)
	assert(game.terrain_patches.size()==6+(1 if game.southgap_ready else 0)+(1 if game.wupper_ready else 0)+(1 if game.whigh_ready else 0)+(1 if game.wtop_ready else 0)+(1 if game.dobraeast_ready else 0)+(1 if game.dobranorth_ready else 0) and game.district.extensions.size()==game.terrain_patches.size())
	assert(game.terrain_patches.scentral.connections.north=="base" and game.terrain_patches.scentral.connections.west=="reast")
	assert(game.terrain_patches.reast.connections.east=="scentral")
	for x in range(2514,3539,2):
		var p=Vector2(x,2032)
		assert(game.scentral.sample_height(p)==game.east.samples[1920*3201+(x+1070)/2])
	for z in range(2032,2801,2):
		var p=Vector2(2514,z)
		assert(game.scentral.sample_height(p)==game.reast.sample_height(p))
	var a=normals(game.reast,true)
	var b=normals(game.scentral,false)
	assert(a.size()==385 and b.size()==385)
	for i in 385:assert(a[i]==b[i],"normal mismatch "+str(i))
	for z in 8:
		var left=game.reast.mesh_for_tile(Vector2i(7,z),game.reast.raw_tile(Vector2i(7,z))).surface_get_arrays(0)
		var right=game.scentral.mesh_for_tile(Vector2i(0,z),game.scentral.raw_tile(Vector2i(0,z))).surface_get_arrays(0)
		for j in 49:
			assert(left[Mesh.ARRAY_VERTEX][j*65+64].y==right[Mesh.ARRAY_VERTEX][j*65].y)
			assert(left[Mesh.ARRAY_NORMAL][j*65+64]==right[Mesh.ARRAY_NORMAL][j*65])
	var rays=0
	var max_err=0.
	var max_live=0
	for i in 8:
		for pair in [[Vector2(2514+i*128+64,2032),Vector2.DOWN],[Vector2(2514,2032+i*96+48),Vector2.RIGHT]]:
			var p=pair[0]
			game.prioritize(Vector3(p.x,0,p.y))
			await physics_frame
			max_live=maxi(max_live,game.scentral.resident.size())
			for offset in [-2.,0.,2.]:
				var q=p+pair[1]*offset
				var h=game.surface_height(Vector3(q.x,0,q.y))
				var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x,h+.05,q.y),Vector3(q.x,h-.05,q.y),1))
				assert(not hit.is_empty(),"seam ray "+str(q))
				max_err=maxf(max_err,absf(hit.position.y-h));rays+=1
	assert(rays==48 and max_err<.025 and max_live<=9)
	game.reset()
	if "--disable-reast" in OS.get_cmdline_user_args():
		game.disable_patch("reast")
		assert(game.scentral_ready and game.playable(Vector3(2700,0,2080)))
		assert(not game.scentral.external_edges.has("west"))
	else:
		game.disable_patch("scentral")
		assert(game.reast_ready and game.playable(Vector3(2300,0,2080)))
		assert(not game.reast.external_edges.has("east"))
	assert(game.terrain_patches.size()==5+(1 if game.southgap_ready else 0)+(1 if game.wupper_ready else 0)+(1 if game.whigh_ready else 0)+(1 if game.wtop_ready else 0)+(1 if game.dobraeast_ready else 0)+(1 if game.dobranorth_ready else 0) and game.district.extensions.size()==game.terrain_patches.size())
	print("PASS two seams 898 exact heights, 385 far and 392 detail normals, ",rays," collision rays error ",max_err," max resident ",max_live)
	quit()
