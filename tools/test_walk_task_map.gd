extends SceneTree
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	game.tasks.configure("")
	press(game,KEY_M);press(game,KEY_U)
	assert(game.walk_task.active and game.walk_marker.visible and game.walk_marker_index==0)
	for i in 30:await physics_frame
	assert(game.walk_task.active and game.tasks.points()==0)
	assert(game.task_hud.get_global_rect().end.y<game.frame_hud.position.y and game.task_hud.get_global_rect().end.x<=root.get_visible_rect().end.x)
	var index=game.walk_task.index;var walked=game.walk_task.walked
	press(game,KEY_M);await physics_frame;await physics_frame
	assert(game.district.walk_route_active and game.district.walk_route_world.size()==17 and not game.walk_marker.visible)
	for i in 12:await physics_frame
	assert(game.walk_task.index==index and game.walk_task.walked==walked)
	press(game,KEY_M);await physics_frame;await physics_frame
	assert(game.walk_task.active and game.walk_marker.visible)
	press(game,KEY_F10);await physics_frame;await physics_frame;assert(game.settings.active and not game.walk_marker.visible)
	press(game,KEY_F10);await physics_frame;await physics_frame;assert(game.walk_marker.visible)
	press(game,KEY_M);press(game,KEY_3);assert(not game.walk_task.active and game.road_task.active and not game.walk_marker.visible and game.tasks.points()==0)
	press(game,KEY_R);assert(not game.walk_task.active and not game.road_task.active)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS map starts walk, 3D waypoint, layout, pause, cancel/teleport, no reward")
	quit()
