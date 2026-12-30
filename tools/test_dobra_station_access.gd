extends SceneTree
# Verify walking from the mapped public approach near Dobrá station after
# leaving a parked car, and board / alight through the normal controls.
var dt=1./60.
func _init():call_deferred("run")
func walk_to(game,target:Vector3,trace:Array):
	var last=game.player.position;var stuck=0
	for i in 1800:
		var p=game.player.position
		var delta=Vector2(target.x-p.x,target.z-p.z)
		if delta.length()<.32:return true
		game.heading=atan2(-delta.x,-delta.y)
		game.stream(p)
		game.motion(dt,1.,0.,false,false)
		await physics_frame
		if i%12==0:trace.append([game.player.position.x,game.player.position.y,game.player.position.z])
		if game.player.position.distance_to(last)<.012:stuck+=1
		else:stuck=0
		if stuck>60:
			print("STATION WALK BLOCK ",p," target ",target)
			for k in game.player.get_slide_collision_count():
				var c=game.player.get_slide_collision(k);print("CONTACT ",c.get_collider().get_path()," normal ",c.get_normal()," pos ",c.get_position())
			return false
		last=game.player.position
	return false
func run():
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--physics-hz="):
			var hz=int(a.get_slice("=",1));assert(hz in [30,60]);Engine.physics_ticks_per_second=hz;dt=1./hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame;game.busy=true
	game.reset()
	var road=Vector3(4825.47,0,1682.02)
	game.prioritize(road)
	game.car.position=game.on_floor(road)
	game.car.rotation.y=-PI/2.
	game.player.position=game.car.position+game.car.basis.x*2
	game.interact();assert(game.driving)
	for i in 25:
		game.motion(dt,0.,0.,true,false);await physics_frame
	game.interact();assert(not game.driving and game.player.visible)
	var trace=[]
	var start=game.player.position
	print("CAR EXIT ",start)
	# Source footway 436173770 joins residential row 260647085 and
	# connects to footway 436173771 near the platform.
	assert(game.train.dobra_access.source=="436173770")
	var way=[Vector3(4817.6,0,1680.97),game.train.dobra_access.lower,game.train.dobra_access.landing]
	game.train.depart_from(1,60.)
	var platform=game.train.platform()
	print("PLATFORM ",platform)
	# Approach the platform through the fitted source-footway connector.
	way.append(platform)
	for p in way:
		if not await walk_to(game,p,trace):
			quit(1);return
		print("REACHED ",game.player.position)
	assert(game.player.is_on_floor() and game.train.can_board(game.player.position))
	var roof=JSON.parse_string(FileAccess.get_file_as_string("res://tools/dobra_canopy.json"))
	assert(game.south.digest(FileAccess.get_file_as_bytes("res://world/suburb_61_28.fm"))==roof.correctedMeshSHA256)
	var roof_point=Vector3(4831.9,roof.roofHeightM,1659.55)
	var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(roof_point+Vector3.UP*.3,roof_point-Vector3.UP*.3,1))
	assert(not hit.is_empty() and hit.collider==game.east.live[Vector2i(61,28)] and absf(hit.position.y-roof.roofHeightM)<.005)
	assert(roof.roofHeightM-game.player.position.y>1.8)
	game.interact();assert(game.train.riding)
	game.interact();assert(not game.train.riding and game.player.visible)
	for i in 30:game.motion(dt,0.,0.,false,false);await physics_frame
	assert(game.player.is_on_floor())
	var return_way=[game.train.dobra_access.landing,game.train.dobra_access.lower,Vector3(4817.6,0,1680.97),start]
	for p in return_way:
		if not await walk_to(game,p,trace):quit(1);return
	game.interact();assert(game.driving)
	var path=OS.get_environment("DOBRA_STATION_TRACE")
	if not path.is_empty():
		var out=FileAccess.open(path,FileAccess.WRITE);out.store_string(JSON.stringify({"carExit":[start.x,start.y,start.z],"platform":[platform.x,platform.y,platform.z],"trace":trace}));out.close()
	print("PASS Dobrá station car exit, source footway, platform, open roof collision, boarding, alighting and return to car")
	game.queue_free();await process_frame;quit()
