extends SceneTree
# Original positional effects only, not actual road controller/real cadence.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	var dt=1./hz
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var s=g.city_sound;var sig=g.life.rubik_signal_visual
	assert(sig.pedestrian_audio_positions.size()==2)
	var src=sig.pedestrian_audio_positions
	var near=src[0]-Vector3.UP*2.38+Vector3.RIGHT*2.
	g.prioritize(near);await physics_frame;await physics_frame
	g.player.position=near;g.driving=false;g.train.riding=false
	g.life.rubik_signal_enabled=true
	var wait0=int(s.event_counts.get("crossing_wait",0))
	g.life.rubik_signal_group=0;g.life.rubik_signal_state=0
	for i in 3*hz:
		g.update_city_sound(dt)
	var waits=int(s.event_counts.get("crossing_wait",0))-wait0
	assert(waits==3)
	assert(s.emitters.crossing_a.position.distance_to(src[0])<.001)
	assert(s.emitters.crossing_a.bus=="FM_Effects" and s.emitters.crossing_a.max_distance==18.)
	assert(s.crossing_mode[1]==-1)
	var walk0=int(s.event_counts.get("crossing_walk",0))
	g.life.rubik_signal_group=g.life.RUBIK_WALK_GROUP;g.life.rubik_signal_state=0
	for i in 3*hz:
		g.update_city_sound(dt)
	var walks=int(s.event_counts.get("crossing_walk",0))-walk0
	assert(walks==8)
	g.life.rubik_signal_state=2
	g.update_city_sound(dt)
	assert(int(s.event_counts.get("crossing_wait",0))==wait0+waits+1)
	var before=s.event_counts.duplicate()
	g.player.position=near-Vector3.UP*5.
	for i in hz:g.update_city_sound(dt)
	assert(int(s.event_counts.get("crossing_wait",0))==int(before.get("crossing_wait",0)))
	assert(not s.emitters.crossing_a.playing and s.crossing_mode[0]==-1)
	g.player.position=near+Vector3.RIGHT*100.
	for i in hz:g.update_city_sound(dt)
	assert(int(s.event_counts.get("crossing_wait",0))==int(before.get("crossing_wait",0)))
	g.player.position=near
	s.toggle_mute()
	for i in hz:g.update_city_sound(dt)
	assert(int(s.event_counts.get("crossing_wait",0))==int(before.get("crossing_wait",0)))
	s.toggle_mute()
	g.update_city_sound(dt)
	assert(s.emitters.crossing_a.position.distance_to(src[0])<.001 and s.crossing_mode[0]==0)
	s.set_paused(true);assert(s.crossing_mode[0]==-1)
	assert(AudioServer.is_bus_mute(AudioServer.get_bus_index("FM_Effects")))
	assert(not s.emitters.crossing_a.playing)
	s.set_paused(false);g.player.position=src[1]-Vector3.UP*2.38
	g.update_city_sound(dt)
	assert(s.crossing_mode[1]==0 and s.crossing_mode[0]==-1 and s.emitters.crossing_b.position.distance_to(src[1])<.001)
	g.life.rubik_signal_enabled=false;g.update_city_sound(dt)
	assert(s.crossing_mode[0]==-1 and s.crossing_mode[1]==-1)
	print("RUBIK CROSSING AUDIO ",hz," two actual source transforms ",src," wait ticks ",waits," walk ticks ",walks," red/clearance immediate, upper-only, distance cutoff, mute, pause, independent source and controller disabled PASS")
	g.queue_free();await process_frame;quit()
