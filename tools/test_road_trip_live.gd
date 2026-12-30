extends SceneTree
# Drive the verified source road path with the actual car physics and
# mission update hook, no location jump after initial test setup.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz;var dt=1./hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var file="user://road_trip_live_%d.cfg"%Time.get_ticks_usec()
	game.tasks.configure(file)
	game.busy=true
	game.life.set_population_enabled(false)
	for index in 2:
		var route:PackedVector3Array=game.road_task.routes[index]
		var n=route.size();game.reset()
		var car=game.car
		game.prioritize(route[0]);car.position=game.on_floor(route[0])+Vector3.UP*.1
		var forward=route[5]-route[0];car.rotation.y=atan2(-forward.x,-forward.z)
		game.player.position=car.position+car.basis.x*2.;game.interact()
		assert(game.driving and game.road_task.begin(index,car.position))
		var progress=0;var stuck=0;var contacts=0;var moved=0.
		var old=game.tasks.points();var result_key=game.road_task.IDS[index]
		for tick in n*24*hz/60:
			await physics_frame
			game.stream(car.position);game.train.tick(dt);game.local_life(dt)
			assert(game.life.vehicles.is_empty() and game.life.walkers.is_empty())
			var p=car.position;var nearest=INF;var last=progress
			for i in range(maxi(0,progress-2),mini(progress+8,n)):
				var dis=Vector2(p.x-route[i].x,p.z-route[i].z).length()
				if dis<nearest:nearest=dis;progress=i
			assert(nearest<6.)
			stuck=stuck+1 if last==progress else 0
			assert(stuck<8*hz or progress>n-25)
			var ahead=route[mini(progress+5,n-1)]-p
			var later=route[mini(progress+15,n-1)]-p
			var turn=wrapf(atan2(-ahead.x,-ahead.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var target=lerpf(14.,5.,smoothstep(.06,.57,bend))
			if progress>n-50:
				target=minf(target,maxf(0.,(n-8-progress)*.65))
			var braking=progress>=n-8
			game.motion(dt,clampf((target-game.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),braking,false)
			game.update_road_task(dt)
			moved+=Vector2(car.position.x-p.x,car.position.z-p.z).length()
			for k in car.get_slide_collision_count():
				if absf(car.get_slide_collision(k).get_normal().y)<.69:contacts+=1
			if not game.road_task.active:break
		assert(result_key in game.tasks.drive_completed,"tour did not award: "+game.road_task.notice)
		assert(game.tasks.points()==(250 if index==0 else 600) and contacts==0)
		var fresh=preload("res://transport_tasks.gd").new();fresh.configure(file)
		assert(fresh.points()==game.tasks.points() and fresh.completed.is_empty())
		print("CAR TOUR ",index," ",hz," Hz distance ",moved," progress ",progress," points ",game.tasks.points()," contacts ",contacts)
	assert(game.city_sound.event_counts.get("confirm",0)==2)
	for suffix in ["",".tmp",".bak",".drive",".drive.tmp",".drive.bak"]:
		if FileAccess.file_exists(file+suffix):DirAccess.remove_absolute(ProjectSettings.globalize_path(file+suffix))
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS two physical road tours, sequential checkpoints, safe stop at goal, unique saved rewards")
	quit()
