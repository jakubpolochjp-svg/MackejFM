extends SceneTree
# Real city physics and input, including the existing Space fast travel.
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;game._unhandled_input(e)
func select_train(game):
	press(game,KEY_M);press(game,KEY_9)
	assert(game.train.riding)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var temp="user://test_rail_tasks_%d.cfg"%Time.get_ticks_usec()
	game.tasks.configure(temp)
	select_train(game)
	var train=game.train
	for i in 6*hz:await physics_frame
	assert(train.dwell==0. and train.riding)
	press(game,KEY_SPACE);assert(game.task_train_target==-1 and train.dwell>0.)
	press(game,KEY_E);assert(not train.riding and game.tasks.points()==0)
	press(game,KEY_R)
	select_train(game)
	assert(train.destination==1)
	for dest in [1,0]:
		var known=game.tasks.points();var denied=false;var steps=0
		assert(game.task_train_target==dest)
		for i in 900*hz:
			await physics_frame
			steps+=1
			if train.destination!=dest:break
			if game.tasks.ridden>300. and not denied:
				press(game,KEY_E);assert(train.riding);denied=true
			if game.tasks.ridden>600. and not game.district.visible and i%hz==0 and i<200*hz:
				press(game,KEY_M)
				var distance=train.distance
				for j in 3:await physics_frame
				assert(distance==train.distance)
				press(game,KEY_M)
		assert(train.destination!=dest and train.dwell>0. and train.riding and denied)
		assert(not game.tasks.invalid and game.tasks.points()==known)
		press(game,KEY_E)
		assert(not train.riding and game.tasks.points()==(150 if dest==1 else 400) and game.tasks.save_ok)
		for i in 30:await physics_frame
		assert(game.player.is_on_floor())
		var restored=preload("res://transport_tasks.gd").new();restored.configure(temp)
		assert(restored.points()==game.tasks.points())
		print("RAIL TASK LIVE ",hz," Hz to ",train.names[dest],", ",steps," ticks, ",game.tasks.points()," pts")
		if dest==1:press(game,KEY_E);assert(train.riding and train.destination==0)
	assert(game.city_sound.event_counts.get("confirm",0)==2)
	game.reset();assert(game.tasks.points()==400 and game.task_train_target==-1)
	for suffix in ["",".tmp",".bak"]:
		if FileAccess.file_exists(temp+suffix):DirAccess.remove_absolute(ProjectSettings.globalize_path(temp+suffix))
	game.queue_free();await process_frame
	print("PASS rail task actual two way service, no Space reward, pause, alight, save")
	quit()
