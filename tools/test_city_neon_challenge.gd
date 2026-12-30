extends SceneTree
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	var before=game.player.position;var train=game.train.distance;var hour=game.cycle.hour
	press(game,KEY_Q);assert(game.practice.active and game.city_sound.paused and game.city_sound.keep_effects)
	press(game,KEY_T);assert(game.practice.challenge and game.practice.remaining==45.)
	var v=Vector2(1280,720);assert(game.practice.fire(game.practice.target_position(0,v),v))
	press(game,KEY_F6);assert(game.city_sound.muted and game.practice.active)
	press(game,KEY_F6);assert(not game.city_sound.muted)
	press(game,KEY_F12);assert(not game.screenshot.available() and not game.screenshot.pending)
	var frame_hz=60
	for j in 45*frame_hz+1:game._physics_process(1./frame_hz)
	assert(game.practice.round_done and game.practice.best==100 and game.practice.score==100)
	assert(game.player.position==before and game.train.distance==train and game.cycle.hour==hour)
	press(game,KEY_R);assert(game.practice.active and not game.practice.challenge and not game.practice.round_done and game.practice.best==100)
	press(game,KEY_Q);assert(not game.practice.active)
	game._physics_process(1./frame_hz);assert(not game.city_sound.paused)
	game.queue_free();await process_frame
	for i in 12:await process_frame
	print("PASS real city NEON challenge, 45s result, city time/position frozen, volume controls and headless screenshot guard")
	quit()
