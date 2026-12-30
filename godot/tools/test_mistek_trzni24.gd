extends SceneTree
func _init():call_deferred("run")
var game
var hz=60
func pt(a):return Vector3(a[0]-1110,0.,a[1]-1070)
func walk(target):
	for step in hz*12:
		game.stream(game.player.position)
		var d=target-game.player.position;d.y=0.
		if d.length()<.22:
			for i in int(hz*.35):
				if game.player.is_on_floor():break
				game.motion(1./hz,0.,0.,false,false);await physics_frame
			return game.player.is_on_floor()
		game.heading=atan2(-d.x,-d.z);game.motion(1./hz,1.,0.,false,false);await physics_frame
	print("CONNECTOR BLOCK ",target," pos ",game.player.position)
	for i in game.player.get_slide_collision_count():
		var c=game.player.get_slide_collision(i);print("contact ",c.get_collider().name," ",c.get_position()," ",c.get_normal())
	return false
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame;game.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/mistek_trzni24_qa.json"))
	var focus=Vector3(-454,0,1207);assert(await game.settle(focus));await physics_frame
	assert(game.model_visible("OB.47636591") and game.replacement_mask.get_pixel(784,0).r>.5)
	var plans=data.sourceArcadeRoutes;var a=plans.filter(func(x):return int(x.id)==47636590)[0];var b=plans.filter(func(x):return int(x.id)==47636550)[0]
	var start=pt(a.samples[0].pos);var end=pt(b.samples[-2].pos)
	# Exact original footway segment 48246464 connecting both source plans.
	var segment=Vector2(646.25,2264.06);var next=Vector2(659.65,2286.68);var way=[start]
	for z in range(2277,2285):
		var q=segment.lerp(next,(float(z)-segment.y)/(next.y-segment.y));way.append(pt([q.x,q.y]))
	way.append(end)
	# Diagnose exact source collision at the failing public connector.
	var from=way[0];var to=way[1];from.y=game.surface_height(from)+1.;to.y=from.y
	var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from,to,1,[game.player.get_rid(),game.car.get_rid()]))
	print("CONNECTOR initial chest ray ",from," to ",to," hit ",hit)
	if not hit.is_empty():
		var shape_node=hit.collider.shape_owner_get_owner(hit.collider.shape_find_owner(hit.shape))
		print("exact blocker ",shape_node.name)
	# The original public aperture does not open the adjacent solid building:
	# this source-footway cross section is inside the legal interior on its
	# backing-wall side. The newly bounded 3m corridor must stop this ray.
	var middle=pt([653.553,2276.3879]);middle.y=game.surface_height(middle)+1.
	var normal=Vector3(-.860365665,0.,.509677273)
	var side=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(middle,middle+normal*2.35,1,[game.player.get_rid(),game.car.get_rid()]))
	assert(not side.is_empty() and absf(side.position.distance_to(middle)-1.5)<.2,"solid backing wall adjacent to source passage")
	var distances=[]
	for direction in 2:
		if direction==1:
			assert(await game.settle(Vector3.ZERO));assert(await game.settle(focus));way.reverse()
		game.prioritize(way[0]);await physics_frame;game.player.position=game.on_floor(way[0]);game.player.velocity=Vector3.ZERO
		for i in 12:game.motion(1./hz,0.,0.,false,false);await physics_frame
		var distance=0.
		for i in range(1,way.size()):
			var previous=game.player.position
			assert(await walk(way[i]),"Trzni24 original connector point "+str(i)+" actual "+str(game.player.position))
			distance+=previous.distance_to(game.player.position)
		distances.append(distance)
	print("PASS original Trzni24 public connector in both directions after reload ",distances," at ",hz," Hz")
	game.queue_free();await process_frame;quit()
