extends SceneTree
# Dummy driver verifies PCM, timing, buses, control and routing, not listening.
func _init():call_deferred("run")
func run():
	var bank=preload("res://sound_synth.gd")
	var s=preload("res://city_audio.gd").new()
	root.add_child(s)
	s.initialize()
	assert(s.banks.size()==22 and s.emitters.size()==17)
	for name in bank.SPECS:
		var stream:AudioStreamWAV=s.banks[name]
		var pcm=stream.data
		assert(stream.mix_rate==bank.RATE and pcm.size()==roundi(bank.SPECS[name][0]*bank.RATE)*2)
		var total=0.
		var peak=0
		for i in range(0,pcm.size(),2):
			var value=pcm.decode_s16(i)
			total+=float(value)*float(value)
			peak=maxi(peak,absi(value))
		var rms=sqrt(total/(pcm.size()/2.))/32767.
		assert(rms>.003 and rms<.6 and peak<31000,name)
		if bank.SPECS[name][1]:
			assert(stream.loop_mode==AudioStreamWAV.LOOP_FORWARD and stream.loop_end==pcm.size()/2,name)
			assert(absi(pcm.decode_s16(0)-pcm.decode_s16(pcm.size()-2))<=1,name)
		else:assert(stream.loop_mode==AudioStreamWAV.LOOP_DISABLED,name)
		print(name," sec ",stream.get_length()," rms ",rms," peak ",peak)
	for name in s.BUSES:assert(AudioServer.get_bus_index(name)>0)
	var a=Vector3.ZERO
	var t=Vector3(10,0,10)
	s.tick(.016,a,a,0.,true,t,4.,t,6.,false,true,false)
	var slow=s.emitters.engine.pitch_scale
	s.tick(.016,a,a,18.,true,t,15.,t,9.,false,true,true)
	assert(s.emitters.engine.pitch_scale>slow)
	assert(s.emitters.rail.position==t+Vector3.UP)
	assert(s.event_counts.get("brake",0)==1)
	s.tick(.016,a,a,18.,true,t,15.,t,9.,false,true,true)
	assert(s.event_counts.brake==1)
	s.reset_motion()
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false)
	s.tick(.016,a+Vector3(1.1,0,0),a,0.,false,t,0.,t,-1.,false,true,false)
	assert(s.event_counts.get("step_hard",0)==1)
	s.reset_motion();s.tick(.016,a,a,0.,false,t,0.,t,-1.,true,true,false)
	s.tick(.016,a+Vector3(1.5,0,0),a,0.,false,t,0.,t,-1.,true,true,false)
	assert(s.event_counts.get("run_hard",0)==1)
	s.effect("pulse","world_fx",a,.5)
	assert(s.event_counts.get("pulse",0)==1)
	s.tick(.016,a,a,0.,false,t,12.,t,-1.,false,true,false,false,true)
	assert(s.emitters.rail_cabin.volume_db>-20. and s.emitters.wind.volume_db< -20.)
	assert(s.event_counts.get("rail_brake",0)==0)
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,false,true)
	assert(s.event_counts.get("rail_brake",0)==1)
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,false,true)
	assert(s.event_counts.rail_brake==1)
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,true,false)
	assert(s.emitters.rail_cabin.volume_db<= -70.)
	s.effect("rail_door","train_fx",t,.38)
	assert(s.event_counts.get("rail_door",0)==1 and s.emitters.train_fx.position==t)
	# Bus idle / acceleration / air braking and door route are separate.
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,false,false,true,t,0.,true)
	var bus_idle=s.emitters.bus_engine.pitch_scale
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,false,false,true,t,8.,true)
	assert(s.emitters.bus_engine.pitch_scale>bus_idle and s.emitters.bus_engine.position==t+Vector3.UP*.65)
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,false,false,true,t,0.,true)
	assert(s.event_counts.get("bus_brake",0)==1)
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,false,false,true,t,0.,true)
	assert(s.event_counts.bus_brake==1)
	s.effect("bus_door","bus_fx",t,.35)
	assert(s.event_counts.get("bus_door",0)==1 and s.emitters.bus_fx.position==t)
	s.tick(.016,a,a,0.,false,t,0.,t,-1.,false,true,false,false,false)
	assert(s.emitters.bus_engine.volume_db<=-70.)
	await process_frame
	s.set_paused(true)
	assert(s.paused)
	for name in s.BUSES:assert(AudioServer.is_bus_mute(AudioServer.get_bus_index(name)))
	s.set_paused(false)
	s.set_volume(.35)
	assert(absf(s.volume-.35)<.00001)
	assert(s.toggle_mute())
	for name in s.BUSES:assert(AudioServer.is_bus_mute(AudioServer.get_bus_index(name)))
	assert(not s.toggle_mute())
	for name in s.BUSES:assert(not AudioServer.is_bus_mute(AudioServer.get_bus_index(name)))
	print("PASS original sound PCM, loops, routed events, positions, pitch, mute and pause")
	quit()
