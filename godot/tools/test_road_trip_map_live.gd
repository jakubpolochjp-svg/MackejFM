extends SceneTree
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;game._unhandled_input(e)
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	assert(game.road_task.valid)
	press(game,KEY_M);press(game,KEY_3)
	assert(game.driving and game.road_task.active and game.road_task.direction==0)
	for i in 12:await physics_frame
	assert(game.road_task.active and game.tasks.points()==0)
	game.task_hud.text=game.tasks.message()+"\n"+game.road_task.message(-game.car.basis.z)
	assert("trasa • M" in game.task_hud.text or "Mimo trasu" in game.task_hud.text)
	await process_frame
	assert(game.task_hud.get_global_rect().end.y<game.frame_hud.position.y)
	assert(game.task_hud.get_global_rect().end.x<=root.get_visible_rect().end.x)
	press(game,KEY_M);await physics_frame;await physics_frame
	assert(game.district.drive_route_active and game.district.drive_route_world.size()>200 and game.district.drive_next.is_finite())
	press(game,KEY_6)
	assert(game.road_task.active and game.road_task.direction==1 and game.tasks.points()==0)
	game.task_hud.text=game.tasks.message()+"\n"+game.road_task.message(-game.car.basis.z)
	await process_frame
	assert(game.task_hud.get_global_rect().end.y<game.frame_hud.position.y and game.task_hud.get_global_rect().end.x<=root.get_visible_rect().end.x)
	press(game,KEY_R)
	assert(not game.road_task.active and game.tasks.points()==0)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS map starts both road tours, route overlay, teleport resets reward, no automatic points")
	quit()
