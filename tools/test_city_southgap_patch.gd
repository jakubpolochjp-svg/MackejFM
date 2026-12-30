extends SceneTree
# Bridge the last half-width gap with three independently verified terrain joins.
func _init():call_deferred("run")
func normals(patch,east):
	var out={}
	for z in 8:
		var col=int(patch.rect.size.x/128)-1 if east else 0
		var mesh=patch.distant[Vector2i(col,z)].mesh.surface_get_arrays(0)
		var pts=mesh[Mesh.ARRAY_VERTEX]
		var n=mesh[Mesh.ARRAY_NORMAL]
		for i in pts.size():
			var p=pts[i]
			if p.x!=(64. if east else -64.):continue
			var key=z*48+int((p.z+48.)/2.)
			var value=Vector4(p.y,n[i].x,n[i].y,n[i].z)
			if out.has(key):assert(out[key]==value)
			out[key]=value
	return out
func step(game):
	game.stream(game.player.position)
	game.motion(1./60.,1.,0.,false,true)
	await physics_frame
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.southgap_ready and game.southgap_buildings_ready)
	assert(game.terrain_patches.size()==7+(1 if game.wupper_ready else 0)+(1 if game.whigh_ready else 0)+(1 if game.wtop_ready else 0)+(1 if game.dobraeast_ready else 0)+(1 if game.dobranorth_ready else 0) and game.district.extensions.size()==game.terrain_patches.size())
	assert(game.terrain_patches.southgap.connections=={"north":"base","west":"scentral","east":"south"})
	for x in range(3538,4051,2):
		var p=Vector2(x,2032)
		assert(game.southgap.sample_height(p)==game.east.samples[1920*3201+(x+1070)/2])
	for z in range(2032,2801,2):
		assert(game.southgap.sample_height(Vector2(3538,z))==game.scentral.sample_height(Vector2(3538,z)))
		assert(game.southgap.sample_height(Vector2(4050,z))==game.south.sample_height(Vector2(4050,z)))
	for pair in [[game.scentral,game.southgap],[game.southgap,game.south]]:
		var a=normals(pair[0],true)
		var b=normals(pair[1],false)
		assert(a.size()==385 and b.size()==385)
		for i in 385:assert(a[i]==b[i],"normal mismatch "+str(i))
		for z in 8:
			var col=int(pair[0].rect.size.x/128)-1
			var left=pair[0].mesh_for_tile(Vector2i(col,z),pair[0].raw_tile(Vector2i(col,z))).surface_get_arrays(0)
			var right=pair[1].mesh_for_tile(Vector2i(0,z),pair[1].raw_tile(Vector2i(0,z))).surface_get_arrays(0)
			for j in 49:
				assert(left[Mesh.ARRAY_VERTEX][j*65+64].y==right[Mesh.ARRAY_VERTEX][j*65].y)
				assert(left[Mesh.ARRAY_NORMAL][j*65+64]==right[Mesh.ARRAY_NORMAL][j*65])
	var checks=[]
	for i in 4:checks.append([Vector2(3538+i*128+64,2032),Vector2.DOWN])
	for i in 8:
		checks.append([Vector2(3538,2032+i*96+48),Vector2.RIGHT])
		checks.append([Vector2(4050,2032+i*96+48),Vector2.RIGHT])
	var rays=0
	var max_err=0.
	var max_live=0
	for pair in checks:
		var p=pair[0]
		game.prioritize(Vector3(p.x,0,p.y))
		await physics_frame
		max_live=maxi(max_live,game.southgap.resident.size())
		for offset in [-2.,0.,2.]:
			var q=p+pair[1]*offset
			var h=game.surface_height(Vector3(q.x,0,q.y))
			var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x,h+.05,q.y),Vector3(q.x,h-.05,q.y),1))
			assert(not hit.is_empty(),"seam ray "+str(q))
			max_err=maxf(max_err,absf(hit.position.y-h));rays+=1
	assert(rays==60 and max_err<.025 and max_live<=9)
	# North seam pedestrian path 233241870, not a paved-car crossing.
	game.reset()
	var a=Vector2(3744.9974,2023.608)
	var b=Vector2(3728.4036,2040.9132)
	var d=(b-a).normalized()
	game.player.position=game.on_floor(Vector3(a.x,0,a.y))
	game.heading=atan2(-d.x,-d.y)
	game.prioritize(game.player.position)
	for i in 420:
		await step(game)
		if game.player.position.z>2040:break
	assert(game.player.position.z>2040 and game.player.is_on_floor())
	game.heading+=PI
	for i in 420:
		await step(game)
		if game.player.position.z<2025:break
	assert(game.player.position.z<2025 and game.player.is_on_floor())
	game.reset()
	var args=OS.get_cmdline_user_args()
	if "--disable-west" in args:
		game.disable_patch("scentral")
		assert(game.southgap_ready and not game.southgap.external_edges.has("west") and game.southgap.external_edges.has("east"))
	elif "--disable-east" in args:
		game.disable_patch("south")
		assert(game.southgap_ready and not game.southgap.external_edges.has("east") and game.southgap.external_edges.has("west"))
	else:
		game.disable_patch("southgap")
		assert(game.scentral_ready and game.south_ready)
		assert(not game.scentral.external_edges.has("east") and not game.south.external_edges.has("west"))
	assert(game.terrain_patches.size()==6+(1 if game.wupper_ready else 0)+(1 if game.whigh_ready else 0)+(1 if game.wtop_ready else 0)+(1 if game.dobraeast_ready else 0)+(1 if game.dobranorth_ready else 0) and game.district.extensions.size()==game.terrain_patches.size())
	print("PASS three seams 1027 exact heights, 770 distant/784 detailed normal pairs, ",rays," collision rays error ",max_err," max resident ",max_live,", pedestrian north round trip")
	quit()
