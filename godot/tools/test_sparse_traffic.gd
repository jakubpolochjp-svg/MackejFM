extends SceneTree
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	game.preferences.configure("")
	assert(game.life.population_enabled and not game.life.sparse_traffic)
	for i in 60:await physics_frame
	assert(game.life.vehicles.size()<=14 and game.life.walkers.size()<=13 and game.life.vehicles.size()>7)
	press(game,KEY_F10);assert(game.settings.active)
	assert(game.settings.panel.get_global_rect().encloses(game.settings.sparse_box.get_global_rect()))
	game.settings.sparse_box.button_pressed=true;assert(game.life.sparse_traffic)
	press(game,KEY_F10);for i in 60:await physics_frame
	assert(game.life.vehicles.size()<=7 and game.life.walkers.size()<=7 and game.life.vehicles.size()>0)
	game.quality(true);for i in 60:await physics_frame
	assert(game.life.vehicles.size()<=4 and game.life.walkers.size()<=3)
	game.quality(false);press(game,KEY_F10);game.settings.traffic_box.button_pressed=false
	assert(not game.life.population_enabled and game.settings.sparse_box.disabled and game.life.vehicles.is_empty())
	game.settings.traffic_box.button_pressed=true;assert(not game.settings.sparse_box.disabled and game.life.sparse_traffic)
	game.settings.sparse_box.button_pressed=false;press(game,KEY_F10);for i in 60:await physics_frame
	assert(game.life.population_enabled and not game.life.sparse_traffic and game.life.vehicles.size()>7)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS sparse density toggle, 14/13 -> 7/7 -> 4/3 in economy, disabled and restored")
	quit()
