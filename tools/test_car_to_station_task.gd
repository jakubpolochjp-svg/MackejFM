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
	for index in 1:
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
	assert(game.city_sound.event_counts.get("confirm",0)==1)
	print("CAR TOUR ARRIVAL ",game.car.position," speed ",game.speed)
	for i in 90:
		if absf(game.speed)<.5:break
		game.motion(dt,0.,0.,true,false);await physics_frame
	game.interact();assert(not game.driving,"safe car exit")
	print("WALK ARRIVAL START ",game.player.position," station task ",game.walk_task.active)
	if not game.walk_task.active:quit(1);return
	game.life.set_population_enabled(true)
	var walked=0.;var peak=0;var contacts=0
	var stuck=0
	for i in 3000:
		if not game.walk_task.active:break
		var target=game.walk_task.next_point();var p=game.player.position;var delta=Vector2(target.x-p.x,target.z-p.z)
		game.heading=atan2(-delta.x,-delta.y);game.stream(p);game.train.tick(dt);game.local_life(dt);peak=maxi(peak,game.life.vehicles.size())
		game.motion(dt,1. if delta.length()>.3 else 0.,0.,false,false);game.update_walk_task(dt);await physics_frame
		var distance=Vector2(game.player.position.x-p.x,game.player.position.z-p.z).length();walked+=distance
		stuck=stuck+1 if distance<.004 else 0
		for k in game.player.get_slide_collision_count():
			var c=game.player.get_slide_collision(k).get_collider()
			if c is AnimatableBody3D and c.collision_layer==2:contacts+=1
		if stuck>120:
			print("WALK BLOCK ",game.player.position," ",target," cp ",game.walk_task.index);quit(1);return
	assert(game.tasks.points()==300 and not game.walk_task.active and contacts==0 and peak>0)
	assert(game.city_sound.event_counts.get("ui",0)>=11 and game.city_sound.event_counts.get("confirm",0)==2)
	print("PASS road tour to Dobrá then actual station walk ",walked," m, NPC peak ",peak," no contacts, total 300 points")
	for suffix in ["",".tmp",".bak",".drive",".drive.tmp",".drive.bak",".station",".station.tmp",".station.bak"]:
		if FileAccess.file_exists(file+suffix):DirAccess.remove_absolute(ProjectSettings.globalize_path(file+suffix))
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS continuous car plus station mission")
	quit()
