extends SceneTree
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var e=InputEventKey.new();e.physical_keycode=KEY_F12;e.pressed=true;game._unhandled_input(e)
	assert(not game.screenshot.available() and not game.screenshot.pending and game.screenshot.last_path=="" and "headless" in game.rescue_note)
	for i in 12:await physics_frame
	assert(game.player.is_on_floor())
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS real F12 headless guard, no fake screenshot, normal controls retained")
	quit()
