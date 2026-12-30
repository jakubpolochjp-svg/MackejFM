extends SceneTree
# Progress is issued by the real input path and live city physics.
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;game._unhandled_input(e)
func select_line(game,line):
	press(game,KEY_M)
	if line=="310":press(game,KEY_TAB)
	press(game,KEY_Y)
	assert(game.bus_pilot.riding and game.bus_pilot.current_line==line)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var temp="user://test_transport_live_%d.cfg"%Time.get_ticks_usec()
	game.tasks.configure(temp)
	assert(game.tasks.points()==0 and game.task_hud.visible)
	press(game,KEY_F5);assert(not game.task_hud.visible)
	press(game,KEY_F5);assert(game.task_hud.visible)
	select_line(game,"309")
	press(game,KEY_E);assert(not game.bus_pilot.riding and game.tasks.points()==0)
	press(game,KEY_E);assert(game.bus_pilot.riding)
	press(game,KEY_R);assert(game.tasks.active_line.is_empty() and game.tasks.points()==0)
	for line in ["309","310"]:
		select_line(game,line)
		var prev=game.tasks.points();var bus=game.bus_pilot
		press(game,KEY_M);assert(not game.task_hud.visible)
		for i in 12:await physics_frame
		assert(game.tasks.ridden==0.)
		press(game,KEY_M);assert(game.task_hud.visible)
		for i in 300*hz:
			await physics_frame
			if bus.arrived:break
		assert(bus.arrived and game.tasks.points()==prev and not game.tasks.invalid)
		for i in roundi(.8*hz):await physics_frame
		assert(bus.can_leave())
		press(game,KEY_E)
		assert(not bus.riding and game.tasks.points()==(80 if line=="309" else 200) and game.tasks.save_ok)
		assert(game.city_sound.event_counts.get("confirm",0)==(1 if line=="309" else 2))
		var restored=preload("res://transport_tasks.gd").new();restored.configure(temp)
		assert(restored.points()==game.tasks.points())
		for i in 20:await physics_frame
		print("TASK LIVE ",line," ",hz," Hz; ",game.tasks.points()," points, ",bus.distance," m; HUD: ",game.task_hud.text.replace("\n"," | "))
	game.reset();assert(game.tasks.points()==200 and game.tasks.active_line.is_empty())
	for suffix in ["",".tmp",".bak"]:
		if FileAccess.file_exists(temp+suffix):DirAccess.remove_absolute(ProjectSettings.globalize_path(temp+suffix))
	game.queue_free();await process_frame
	print("PASS real two-way task, UI hide/pause, cancel, arrival exit, save/reload and reset")
	quit()
