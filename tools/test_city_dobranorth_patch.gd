extends SceneTree
# Actual city with two seams. Inspect real mesh normal arrays and physics
# across old and adjacent extension, plus map move and registry removal.
func _init():call_deferred("run")
func seam_normals(patch,edge):
	var out={}
	for x in 8:
		var y=0 if edge=="north" else 7
		var m=patch.distant[Vector2i(x,y)].mesh.surface_get_arrays(0)
		var points:PackedVector3Array=m[Mesh.ARRAY_VERTEX]
		var normals:PackedVector3Array=m[Mesh.ARRAY_NORMAL]
		for i in points.size():
			var p=points[i]
			if p.z!=(-48. if edge=="north" else 48.):continue
			var key=x*64+int((p.x+64.)/2.)
			var value=Vector4(p.y,normals[i].x,normals[i].y,normals[i].z)
			if out.has(key):assert(out[key]==value)
			out[key]=value
	return out
func step(game,throttle,run=false):
	game.stream(game.player.position)
	game.motion(1./60.,throttle,0.,false,run)
	await physics_frame
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.south_ready and game.dobraeast_ready and game.dobranorth_ready)
	assert(game.terrain_patches.size()>=3 and game.district.extensions.size()==game.terrain_patches.size())
	assert(game.terrain_patches.dobranorth.connections.west=="base" and game.terrain_patches.dobranorth.connections.south=="dobraeast")
	assert(game.terrain_patches.dobraeast.connections.north=="dobranorth")
	assert(game.district.map_rect==Rect2(-2094,-1808,8448 if game.dobraeast_ready or game.dobranorth_ready else 7424,4608))
	assert(game.playable(Vector3(5700,0,-650)))
	assert(game.playable(Vector3(5700,0,-273.)))
	assert(game.playable(Vector3(5700,0,-272.)))
	assert(game.playable(Vector3(5700,0,-271.)))
	assert(not game.playable(Vector3(5700,0,-1060)))
	for z in range(-1040,-271,2):
		var p=Vector2(5330,z)
		assert(game.dobranorth.sample_height(p)==game.east.samples[int((z+1808)/2)*3201+3200])
	for x in range(5330,6355,2):
		var p=Vector2(x,-272)
		assert(game.dobranorth.sample_height(p)==game.dobraeast.sample_height(p))
	var a=seam_normals(game.dobranorth,"south")
	var b=seam_normals(game.dobraeast,"north")
	assert(a.size()==513 and b.size()==513)
	for i in 513:assert(a[i]==b[i],"normal mismatch "+str(i))
	# Both detail meshes are checked too, by their actual shared edge.
	for x in 8:
		var top=game.dobranorth.mesh_for_tile(Vector2i(x,7),game.dobranorth.raw_tile(Vector2i(x,7))).surface_get_arrays(0)
		var bottom=game.dobraeast.mesh_for_tile(Vector2i(x,0),game.dobraeast.raw_tile(Vector2i(x,0))).surface_get_arrays(0)
		for j in 65:
			var it=48*65+j
			assert(top[Mesh.ARRAY_VERTEX][it].y==bottom[Mesh.ARRAY_VERTEX][j].y)
			assert(top[Mesh.ARRAY_NORMAL][it]==bottom[Mesh.ARRAY_NORMAL][j])
	var max_error=0.
	var rays=0
	var max_groups=0
	for i in 8:
		var p=Vector2(5330+i*128+64,-272)
		# Collision heights at both sides and exact seam, excluding
		# detailed roofs if they exist; query the terrain bodies only.
		game.prioritize(Vector3(p.x,0,p.y))
		await physics_frame
		max_groups=maxi(max_groups,game.dobraeast.resident.size()+game.dobranorth.resident.size())
		for offset in [-2.,0.,2.]:
			var q=p+Vector2(0,offset)
			var h=game.surface_height(Vector3(q.x,0,q.y))
			var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x,h+.05,q.y),Vector3(q.x,h-.05,q.y),1))
			assert(not hit.is_empty(),"seam ray "+str(q))
			max_error=maxf(max_error,absf(hit.position.y-h));rays+=1
	assert(max_error<.025 and rays==24 and max_groups<=18)
	# Map M -> I actual input, then normal car motion.
	game.busy=false
	game.district.show()
	var event=InputEventKey.new()
	event.physical_keycode=KEY_I;event.pressed=true
	game._unhandled_input(event)
	game.busy=true
	assert(game.driving and not game.district.visible)
	var start=game.car.position
	for i in 90:
		game.stream(game.car.position)
		game.motion(1./60.,1.,0.,false,false)
		await physics_frame
	assert(game.car.position.distance_to(start)>2. and game.car.is_on_floor())
	# Walk along the mapped Dobrá Vrchy source row across adjacent seam.
	game.reset()
	var p=Vector2(5681.5383,-283.7007)
	var q=Vector2(5672.2161,-261.8333)
	var d=(q-p).normalized()
	game.player.position=game.on_floor(Vector3(p.x,0,p.y))
	game.heading=atan2(-d.x,-d.y)
	game.prioritize(game.player.position)
	for i in 420:
		await step(game,1.,true)
		if game.player.position.z>-264.:break
	assert(game.player.position.z>-264. and game.player.is_on_floor())
	game.heading+=PI
	for i in 420:
		await step(game,1.,true)
		if game.player.position.z<-280.:break
	assert(game.player.position.z<-280. and game.player.is_on_floor())
	game.reset()
	assert(game.dobraeast.resident.is_empty() and game.dobranorth.resident.is_empty())
	# Disable the new patch; west base remains and its north apron is closed.
	if "--disable-dobraeast" in OS.get_cmdline_user_args():
		game.disable_patch("dobraeast")
		assert(game.dobranorth_ready and game.terrain_patches.size()>=2)
		assert(not game.terrain_patches.dobranorth.connections.has("south") and not game.dobranorth.external_edges.has("south"))
		assert(not game.playable(Vector3(5700,0,-268.)))
	else:
		game.disable_patch("dobranorth")
		assert(game.dobraeast_ready and game.terrain_patches.size()>=2)
		assert(not game.terrain_patches.dobraeast.connections.has("north") and not game.dobraeast.external_edges.has("north"))
		assert(not game.playable(Vector3(5700,0,-276.)))
	print("PASS three-patch registry, base 385 + adjacent 513 exact samples, 513 far/520 detail normals match, ",rays," seam rays, error ",max_error," max resident ",max_groups," map I and pedestrian round trip")
	quit()
