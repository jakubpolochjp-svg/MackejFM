extends SceneTree
# Real production city scene, actual streamed NPCs and F10 setting, dummy audio.
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	game.preferences.configure("")
	game.visit(6);game.busy=false
	for i in 3*hz:await physics_frame
	var mixer=game.city_sound;var voices=mixer.traffic_voices;var actor=game.car.position if game.driving else game.player.position
	var present={}
	for a in game.life.vehicles:
		if a.root.position.distance_to(actor)<70.:present[a.order]=a.root.position
	var count=0
	for i in 2:
		var voice=voices[i]
		if present.has(voice.id) and voice.gain>.002:
			count+=1
			assert(mixer.emitters[mixer.TRAFFIC_IDS[i]].position.distance_to(present[voice.id]+Vector3.UP*.4)<3.)
	assert(count>=1 and count<=2,"No actual traffic voice at map start")
	assert(voices[0].id!=voices[1].id)
	press(game,KEY_F10);assert(game.settings.active)
	game.settings.traffic_box.button_pressed=false
	assert(game.life.vehicles.is_empty())
	press(game,KEY_F10)
	for i in hz:await physics_frame
	for i in 2:assert(voices[i].id==-1 and mixer.emitters[mixer.TRAFFIC_IDS[i]].volume_db<=-70.)
	press(game,KEY_F10);game.settings.traffic_box.button_pressed=true;press(game,KEY_F10)
	for i in 3*hz:await physics_frame
	assert(voices[0].id>=0 or voices[1].id>=0)
	press(game,KEY_F6);assert(mixer.muted and AudioServer.is_bus_mute(AudioServer.get_bus_index("FM_Vehicles")))
	press(game,KEY_F6);assert(not mixer.muted)
	game.queue_free();await process_frame
	print("PASS real city traffic mix, map start, NPC switch off/restore, F6; voices ",count," rate ",hz)
	quit()
