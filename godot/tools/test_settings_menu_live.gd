extends SceneTree
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;game._unhandled_input(e)
func click(control):
	var e=InputEventMouseButton.new()
	e.button_index=MOUSE_BUTTON_LEFT;e.position=control.get_global_transform_with_canvas()*(control.size*.5);e.global_position=e.position;e.pressed=true
	var move=InputEventMouseMotion.new();move.position=e.position;move.global_position=e.position;root.push_input(move,true)
	root.push_input(e,true)
	e=e.duplicate();e.pressed=false;root.push_input(e,true);await process_frame
	print("CLICK ",control.text," at ",e.position," hover ",root.gui_get_hovered_control())
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var temp="user://settings_live_%d.cfg"%Time.get_ticks_usec();game.preferences.configure(temp)
	press(game,KEY_M);press(game,KEY_Y);assert(game.bus_pilot.riding)
	var bus=game.bus_pilot
	for i in 300:await physics_frame
	assert(bus.distance>0.)
	press(game,KEY_F10);assert(game.settings.active and game.settings.visible and game.city_sound.paused and not game.task_hud.visible)
	await process_frame
	var menu=game.settings
	var screen=root.get_visible_rect()
	var rect=menu.panel.get_global_rect()
	assert(screen.encloses(rect),str(screen)+" vs "+str(rect))
	var before=bus.distance;var dwell=game.train.dwell
	for i in 30:await physics_frame
	assert(bus.distance==before and game.train.dwell==dwell)
	await click(menu.mute_box);assert(game.city_sound.muted)
	await click(menu.economy_box);assert(game.economy and game.get_viewport().msaa_3d==Viewport.MSAA_DISABLED)
	await click(menu.shadows_box);assert(not game.sun.shadow_enabled)
	await click(menu.stats_box);assert(game.stats)
	await click(menu.tasks_box);assert(not game.show_tasks)
	await click(menu.sparse_box);assert(game.life.sparse_traffic)
	await click(menu.traffic_box);assert(menu.sparse_box.disabled and not game.life.population_enabled and game.life.vehicles.is_empty() and game.life.walkers.is_empty())
	menu.volume_slider.value=35.;assert(is_equal_approx(game.city_sound.volume,.35))
	await click(menu.resume_button);assert(not menu.active and not game.city_sound.paused and not game.task_hud.visible)
	for i in 15:await physics_frame
	assert(bus.distance>before and game.life.vehicles.is_empty() and game.life.walkers.is_empty())
	var reload=preload("res://game_preferences.gd").new();reload.configure(temp)
	assert(reload.values==game.preferences.values and reload.values.muted and reload.values.economy and not reload.values.traffic and reload.values.sparse_traffic)
	press(game,KEY_M);assert(game.district.visible)
	press(game,KEY_F10);assert(menu.active)
	await click(menu.defaults_button);assert(not game.economy and game.sun.shadow_enabled and game.show_tasks and not game.city_sound.muted and game.life.population_enabled and not game.life.sparse_traffic)
	press(game,KEY_ESCAPE);assert(not menu.active and game.district.visible and game.city_sound.paused)
	press(game,KEY_M);assert(not game.district.visible)
	for i in 30:await physics_frame
	assert(game.life.vehicles.size()>0)
	press(game,KEY_F7);assert(is_equal_approx(game.city_sound.volume,.7))
	reload.configure(temp);assert(is_equal_approx(reload.values.volume,.7))
	var mode=game.economy;press(game,KEY_F4);assert(game.economy!=mode)
	reload.configure(temp);assert(reload.values.economy==game.economy)
	for suffix in ["",".tmp",".bak"]:
		if FileAccess.file_exists(temp+suffix):DirAccess.remove_absolute(ProjectSettings.globalize_path(temp+suffix))
	print("PASS native settings menu, screen fit ",rect,", clicked toggles and resume, physics/audio pause, map overlay, defaults, hotkeys and persisted actual settings")
	game.queue_free();await process_frame
	for i in 12:await process_frame
	quit()
