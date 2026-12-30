extends SceneTree
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	press(game,KEY_M);press(game,KEY_6)
	for i in 30:await physics_frame
	assert(game.driving and game.car.is_on_floor())
	game.tasks.configure("")
	press(game,KEY_E);assert(not game.driving and game.player.visible and game.walk_task.active and game.walk_task.task_id==game.walk_task.STATION_ID and not game.road_task.active)
	game.busy=true
	print("MAP CAR EXIT ",game.player.position," access lower ",game.train.dobra_access.lower," landing ",game.train.dobra_access.landing)
	var way=[Vector3(4825.47,0,1680.02),Vector3(4817.6,0,1680.97),game.train.dobra_access.lower,game.train.dobra_access.landing,Vector3(4834.007,0,1658.075)]
	var moved=0.;var peak=0;var contacts=0;var trace=[]
	var stuck=0
	for i in 3000:
		if not game.walk_task.active:break
		var target=game.walk_task.next_point();var p=game.player.position;var delta=Vector2(target.x-p.x,target.z-p.z)
		game.heading=atan2(-delta.x,-delta.y);game.stream(p);game.train.tick(dt);game.local_life(dt);peak=maxi(peak,game.life.vehicles.size())
		game.motion(dt,1. if delta.length()>.3 else 0.,0.,false,false);game.update_walk_task(dt);await physics_frame
		var distance=Vector2(game.player.position.x-p.x,game.player.position.z-p.z).length();moved+=distance
		stuck=stuck+1 if distance<.004 else 0
		for k in game.player.get_slide_collision_count():
			var c=game.player.get_slide_collision(k).get_collider()
			if c is AnimatableBody3D and c.collision_layer==2:contacts+=1
		if i%hz==0:trace.append([game.player.position.x,game.player.position.y,game.player.position.z])
		if stuck>120:print("BLOCK ",game.player.position," target ",target," cp ",game.walk_task.index);quit(1);return
	assert(game.player.is_on_floor() and contacts==0 and game.tasks.points()==50 and not game.walk_task.active and not game.walk_marker.visible)
	assert(game.city_sound.event_counts.get("ui",0)>=4 and game.city_sound.event_counts.get("confirm",0)==1)
	print("PASS station walk mission +50; map station walking ",moved," m, peak NPC ",peak," contacts ",contacts)
	var path=OS.get_environment("DOBRA_MAP_WALK_TRACE")
	if not path.is_empty():var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify({"moved":moved,"peakNPC":peak,"contacts":contacts,"trace":trace}));f.close()
	game.queue_free();await process_frame;quit()
