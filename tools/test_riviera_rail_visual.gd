extends SceneTree
# Confirm actual mesh geometry, clearance on real collision terrain, old train unchanged.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	var rail=game.riviera_rail
	assert(rail.valid and rail.spans.size()==4 and game.district.rail_studies.size()==4)
	assert(rail.groups.size()>4 and rail.groups.size()<30)
	var route=FileAccess.get_file_as_bytes("res://world/service.fm").to_vector3_array()
	assert(game.train.route==route)
	var total=0.
	var old=0
	var fresh=0
	for span in rail.spans:
		for i in range(span.size()-1):
			total+=Vector2(span[i+1].x-span[i].x,span[i+1].z-span[i].z).length()
		for p in span:
			if p.z<2032:old+=1
			else:fresh+=1
	assert(absf(total-979.744)<.1 and old>200 and fresh>600)
	var min_gap=INF
	var max_gap=-INF
	var rays=0
	var triangles=0
	for key in rail.groups:
		var view=rail.groups[key]
		assert(view is MeshInstance3D and view.get_child_count()==0 and view.visibility_range_end==215.)
		var m=view.mesh.surface_get_arrays(0)
		var points=m[Mesh.ARRAY_VERTEX]
		var uv=m[Mesh.ARRAY_TEX_UV]
		var indexes=m[Mesh.ARRAY_INDEX]
		assert(points.size()==uv.size() and indexes.size()%3==0)
		triangles+=indexes.size()/3
		game.prioritize(view.position+Vector3(64,0,64))
		await physics_frame
		var focus=Vector3.INF
		for i in range(0,points.size(),4):
			var p=points[i]+view.position
			if not focus.is_finite() or p.distance_squared_to(focus)>64.:
				focus=p
				game.prioritize(p)
				await physics_frame
			assert(not game.wet_at(p))
			assert(is_equal_approx(absf(uv[i].x),1.59) or uv[i].x==0.)
			var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.1,p-Vector3.UP*.6,1))
			assert(not hit.is_empty(),"no terrain under rail "+str(p))
			var gap=p.y-hit.position.y
			min_gap=minf(min_gap,gap)
			max_gap=maxf(max_gap,gap)
			assert(gap>.015 and gap<.26,"unsupported or buried visual strip "+str(p)+" gap "+str(gap))
			rays+=1
	assert(rays>1000 and triangles>3000)
	game.disable_patch("riviera")
	assert(not rail.visible and game.district.rail_studies.is_empty() and game.train.route==route)
	print("PASS rail visual ",total,"m, ",rail.groups.size()," mesh groups ",triangles," triangles, ",rays," collision terrain rays, gap ",min_gap,"..",max_gap,"m; old train unchanged")
	quit()
