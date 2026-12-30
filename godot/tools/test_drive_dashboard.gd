extends SceneTree
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	assert(not game.drive_dashboard.visible)
	press(game,KEY_M);press(game,KEY_3)
	for i in 12:await physics_frame
	assert(game.driving and game.drive_dashboard.visible)
	var d=game.drive_dashboard
	var rect=d.get_global_rect();assert(root.get_visible_rect().encloses(rect) and rect.end.y<game.hint.position.y and d.mouse_filter==Control.MOUSE_FILTER_IGNORE)
	d.update_state(12.5,false);assert(d.shown_speed==45. and d.gear=="D" and not d.brake)
	d.update_state(-5.,true);assert(d.shown_speed==18. and d.gear=="R" and d.brake)
	press(game,KEY_M);await physics_frame;await physics_frame;assert(not d.visible)
	press(game,KEY_M);await physics_frame;await physics_frame;assert(d.visible)
	press(game,KEY_F10);await physics_frame;await physics_frame;assert(not d.visible)
	press(game,KEY_F10);await physics_frame;await physics_frame;assert(d.visible)
	press(game,KEY_R);await physics_frame;assert(not d.visible)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS speedometer real mode/layout, forward/reverse, brake, map and settings hidden")
	quit()
