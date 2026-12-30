extends SceneTree
# Test the actual city entry and pause boundary, not just the standalone UI.
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new()
	e.physical_keycode=key
	e.pressed=true
	game._unhandled_input(e)

func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	assert(game.city_sound.started)
	assert(not game.driving and not game.practice.active)
	var before=game.player.position
	var train_before=game.train.distance
	press(game,KEY_Q)
	assert(game.practice.active and game.city_sound.paused and game.city_sound.keep_effects)
	game._physics_process(.016)
	assert(game.player.position==before and game.train.distance==train_before)
	var v=Vector2(1280,720)
	assert(game.practice.fire(game.practice.target_position(0,v),v))
	assert(game.city_sound.event_counts.get("pulse",0)==1)
	press(game,KEY_Q)
	assert(not game.practice.active)
	game._physics_process(.016)
	assert(not game.city_sound.paused)
	game.driving=true
	press(game,KEY_Q)
	assert(not game.practice.active)
	game.driving=false
	press(game,KEY_F6)
	assert(game.city_sound.muted)
	press(game,KEY_F6)
	assert(not game.city_sound.muted)
	print("PASS actual city audio controls and isolated practice pause/resume, no NPC raycast")
	quit()
