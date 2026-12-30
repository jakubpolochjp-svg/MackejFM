extends SceneTree
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.preferences.configure("")
	var before=g.cycle.hour
	press(g,KEY_Q)
	for i in 12:await physics_frame
	assert(not g.district.visible and not g.settings.active and not g.city_sound.paused)
	assert(g.cycle.hour>=before and not g.hint.text.contains("arkáda"))
	for node in g.get_children():assert(not str(node.get_script()).contains("arcade_range"))
	press(g,KEY_F6);assert(g.city_sound.muted);press(g,KEY_F6);assert(not g.city_sound.muted)
	press(g,KEY_M);assert(g.district.visible);press(g,KEY_M);assert(not g.district.visible)
	print("PASS rejected isolated arcade removed; Q no longer opens UI/pauses city, normal input remains")
	g.queue_free();await process_frame;for i in 12:await process_frame
	quit()
