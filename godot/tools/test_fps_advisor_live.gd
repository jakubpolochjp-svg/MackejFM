extends SceneTree
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	assert(not game.frame_monitor.enabled and not game.economy)
	var m=game.frame_monitor;m.configure(true)
	var t=Time.get_ticks_usec();var resolution=Vector2i(1280,720)
	m.observe(t,true,"walk",false,resolution,14,13)
	for i in 260:t+=40000;m.observe(t,true,"walk",false,resolution,14,13)
	assert(m.advisory_left>0. and not game.economy and not m.recording)
	game._process(.25)
	assert(game.frame_hud.visible and "F4" in game.frame_hud.text and not game.economy)
	game.district.show();game._process(.25);assert(not game.frame_hud.visible)
	game.district.hide();m.configure(false)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS injected advisory shown in real city HUD, no automatic quality change, map pause")
	quit()
