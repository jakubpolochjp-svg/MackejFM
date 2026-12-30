extends SceneTree
func _init():call_deferred("run")
func candidate(id:int,x:float,speed:float)->Dictionary:return {"id":id,"pos":Vector3(x,0,0),"speed":speed}
func run():
	var mixer=preload("res://city_audio.gd").new();root.add_child(mixer);mixer.initialize()
	var actor=Vector3.ZERO
	var a=candidate(10,12.,3.);var b=candidate(20,14.,8.);var c=candidate(30,18.,2.)
	var ids=[10,20]
	for i in 60:mixer.update_traffic_mix(1./60.,actor,[a,b,c],false)
	for i in 2:
		assert(mixer.traffic_voices[i].id==ids[i])
		assert(absf(mixer.traffic_voices[i].gain-.13)<.001)
	# Reorder two equally near vehicles, plus a third marginal rival.
	a.pos.x=15.;b.pos.x=12.;c.pos.x=10.
	for i in 60:mixer.update_traffic_mix(1./60.,actor,[c,b,a],false)
	assert(mixer.traffic_voices[0].id==10 and mixer.traffic_voices[1].id==20)
	# A genuinely nearer new car gets one voice only after a fade-out.
	a.pos.x=40.;c.pos.x=3.
	var old_position=mixer.emitters.traffic.position
	mixer.update_traffic_mix(1./60.,actor,[a,b,c],false)
	assert(mixer.traffic_voices[0].id==10 and mixer.emitters.traffic.position==old_position)
	assert(mixer.traffic_voices[0].gain<.13 and mixer.traffic_voices[0].gain>.1)
	for i in 60:mixer.update_traffic_mix(1./60.,actor,[a,b,c],false)
	assert(mixer.traffic_voices[0].id==30 and mixer.traffic_voices[1].id==20)
	assert(mixer.emitters.traffic.position==c.pos+Vector3.UP*.4)
	# Pitch changes ramp over frames rather than jumping during acceleration.
	var old_pitch=mixer.traffic_voices[0].pitch;c.speed=18.
	mixer.update_traffic_mix(1./60.,actor,[a,b,c],false)
	assert(mixer.traffic_voices[0].pitch>old_pitch and mixer.traffic_voices[0].pitch-old_pitch<.03)
	# Riding cabin cuts external traffic; vanished actors fade, no third voice.
	for i in 60:mixer.update_traffic_mix(1./60.,actor,[b,c],true)
	assert(absf(mixer.traffic_voices[0].gain-.07)<.001 and absf(mixer.traffic_voices[1].gain-.07)<.001)
	for i in 60:mixer.update_traffic_mix(1./60.,actor,[],false)
	assert(mixer.traffic_voices[0].id==-1 and mixer.traffic_voices[1].id==-1)
	assert(mixer.emitters.traffic.volume_db<=-70. and mixer.emitters.traffic_b.volume_db<=-70.)
	for i in 30:mixer.update_traffic_mix(1./30.,actor,[a,b,c],false)
	mixer.reset_motion();assert(mixer.traffic_voices[0].id==-1 and mixer.traffic_voices[1].id==-1)
	mixer.set_paused(true);assert(mixer.paused and AudioServer.is_bus_mute(AudioServer.get_bus_index("FM_Vehicles")))
	mixer.set_paused(false);mixer.toggle_mute();assert(AudioServer.is_bus_mute(AudioServer.get_bus_index("FM_Vehicles")))
	print("PASS two stable traffic voices, hysteresis, fades, pitch, cab volume, reset, pause and mute")
	mixer.queue_free();await process_frame;quit()
