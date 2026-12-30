extends SceneTree
# Test only the real game's input, pause and CSV plumbing. Enabling the
# monitor in headless below is a test injection, not measured graphics FPS.
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;game._unhandled_input(e)
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var monitor=game.frame_monitor
	assert(not monitor.enabled)
	press(game,KEY_F9);assert(not monitor.recording)
	monitor.configure(true)
	press(game,KEY_F9);assert(monitor.recording)
	var path="user://frame_live_test_%d.csv"%Time.get_ticks_usec();monitor.output=path
	for i in 30:await process_frame
	assert(not monitor.rows.is_empty() and game.frame_hud.visible)
	press(game,KEY_M)
	var count=monitor.rows.size()
	for i in 15:await process_frame
	assert(monitor.rows.size()==count and not game.frame_hud.visible)
	press(game,KEY_M);press(game,KEY_F10)
	for i in 15:await process_frame
	assert(monitor.rows.size()==count and not game.frame_hud.visible)
	press(game,KEY_F10)
	for i in 30:await process_frame
	assert(monitor.rows.size()>count)
	press(game,KEY_F9)
	assert(not monitor.recording and FileAccess.file_exists(path))
	var data=FileAccess.get_file_as_string(path)
	assert(data.contains("frame_ms") and data.contains("walk"))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	monitor.configure(false)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS frame monitor input, active frame capture, map/settings exclusion, CSV; injected headless mode, NOT graphics FPS")
	quit()
