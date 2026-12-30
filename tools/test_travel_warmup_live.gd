extends SceneTree
# Map travel already deliberately changes location. Warmup must not
# move the body after that, advance traffic, or pollute active FPS samples.
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;game._unhandled_input(e)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var monitor=game.frame_monitor
	monitor.configure(true)
	var path="user://travel-warmup-test-%d.csv"%Time.get_ticks_usec()
	monitor.begin_benchmark(path,120.)
	press(game,KEY_M);press(game,KEY_V)
	assert(game.driving and game.travel_phase==2 and game.travel_label.visible)
	var car=game.car.position;var train=game.train.distance;var rows=monitor.rows.size()
	for i in 120:
		if game.travel_phase==0:break
		await physics_frame
		assert(game.car.position==car and game.train.distance==train)
	assert(game.travel_phase==0 and not game.travel_label.visible and game.travel_warmup_us>0 and game.travel_resume_pending, "phase=%d label=%s warm=%d pending=%s"%[game.travel_phase,game.travel_label.visible,game.travel_warmup_us,game.travel_resume_pending])
	assert(monitor.rows.size()==rows)
	print("CAR WARMUP ",game.travel_warmup_us," us no move, no simulation advance")
	for i in 24:await physics_frame
	assert(game.car.is_on_floor() and not game.travel_resume_pending)
	press(game,KEY_M);press(game,KEY_U)
	assert(not game.driving and game.travel_phase==2)
	var person=game.player.position
	for i in 120:
		if game.travel_phase==0:break
		await physics_frame
		assert(game.player.position==person)
	assert(game.travel_phase==0 and game.travel_warmup_us>0)
	print("WALK WARMUP ",game.travel_warmup_us," us")
	press(game,KEY_M);press(game,KEY_9)
	assert(game.train.riding and game.travel_phase==0 and not game.travel_label.visible)
	press(game,KEY_R)
	assert(game.travel_phase==2)
	press(game,KEY_M);assert(game.district.visible and game.travel_phase==0 and not game.travel_label.visible)
	press(game,KEY_Y);assert(game.bus_pilot.riding and game.travel_phase==0)
	monitor.stop_benchmark()
	if FileAccess.file_exists(path):DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	monitor.configure(false)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS map travel prewarm ",hz," Hz, car/walk stationary, load exclusion, normal bus/train and cancel")
	quit()
