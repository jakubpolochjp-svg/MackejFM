extends SceneTree
# Exact second conflict fixture from the Místek–Dobrá live driving trace.
# A descending main road meets a side road: current elevations differ,
# but predicted road heights converge. The test driver yields early.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz;var dt=1./hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);game.busy=true;await physics_frame
	game.reset()
	var life=game.life;assert(life.vehicles.is_empty())
	var f=FileAccess.open("res://tools/mistek_dobra_lanes.fm",FileAccess.READ);var n=f.get_32();var coords=f.get_buffer(n*8).to_float32_array()
	var route=PackedVector3Array()
	for i in n:route.append(Vector3(coords[i*2],0,coords[i*2+1]))
	var start=Vector3(3458.01928710938,5.91043472290039,1218.4814453125)
	game.prioritize(start);game.car.position=start;game.car.rotation.y=-1.56227266788483
	game.player.position=start+game.car.basis.x*2;game.interact();assert(game.driving)
	game.speed=13.8564683746299
	life.spawn_car(life.lanes[19],757,19)
	var a=life.vehicles[0];a.at=757.506976376888;a.speed=7.6646145784533;a.cruise=8.5
	a.root.transform=life.route_pose(a,0.);a.forward=-a.root.basis.z
	var helper=preload("res://tools/cautious_drive.gd").new();var progress=5305;var far=Vector3(7000,0,5000)
	var first_limit=helper.crossing_limit(life,route,progress,game.car.transform,game.speed,Callable(game,"road_height"))
	assert(first_limit<game.speed,"no early downhill yield")
	var yield_steps=0;var contacts=0;var cap=first_limit;var gap=INF
	for tick in range(25*hz):
		await physics_frame;game.stream(game.car.position)
		if tick%maxi(1,roundi(.12*hz))==0:
			life.predict_crossings();life.predict_player_crossings(game.car.transform,game.speed,Callable(game,"road_height"))
		life.move_car(a,dt,game.car.position,game.car.position,far,game.car.transform)
		var p=game.car.position;var distance=INF
		for j in range(maxi(0,progress-2),mini(progress+8,n)):
			var d=Vector2(p.x-route[j].x,p.z-route[j].z).length()
			if d<distance:distance=d;progress=j
		if progress>=5360:break
		if tick%maxi(1,roundi(.10*hz))==0:cap=helper.crossing_limit(life,route,progress,game.car.transform,game.speed,Callable(game,"road_height"))
		var ahead=route[mini(progress+5,n-1)]-p;var later=route[mini(progress+15,n-1)]-p
		var turn=wrapf(atan2(-ahead.x,-ahead.z)-game.car.rotation.y,-PI,PI)
		var bend=absf(wrapf(atan2(-later.x,-later.z)-game.car.rotation.y,-PI,PI))
		var target=lerpf(14.,5.,smoothstep(.06,.57,bend))
		var d=game.car.to_local(a.root.position);var along=-d.z
		if along>0 and along<22. and absf(d.x)<2.1 and absf(d.y)<2.1:target=minf(target,maxf(0.,(along-6.5)*.8))
		if cap<target:yield_steps+=1
		target=minf(target,cap)
		game.motion(dt,clampf((target-game.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
		gap=minf(gap,game.car.position.distance_to(a.root.position))
		for i in game.car.get_slide_collision_count():
			if game.car.get_slide_collision(i).get_collider()==a.root:contacts+=1
	print("DOWNHILL ",hz," initial yield cap ",first_limit," progress ",progress," NPC contacts ",contacts," yield steps ",yield_steps," min center gap ",gap)
	if progress<5360 or contacts>0 or yield_steps==0:
		push_error("downhill crossing did not clear: player "+str(game.car.position)+" NPC "+str(a.root.position)+" dir "+str(a.forward));quit(1);return
	print("PASS real downhill junction fixture")
	game.queue_free();await process_frame;quit()
