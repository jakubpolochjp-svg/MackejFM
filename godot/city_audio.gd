extends Node3D
# Runtime SFX mixer. Headless routing tests do not imply audible playback.
const Synth=preload("res://sound_synth.gd")
const BUSES=["FM_Ambience","FM_Vehicles","FM_Effects"]
var banks={}
var gear=1
var electric=false
var engine_pitch=.68
var shift_time=0.
const SHIFT_UP=[5.4,10.2,15.2,19.5]
var emitters={}
var started=false
var muted=false
var volume=0.8
var paused=false
var keep_effects=false
var previous=Vector3.INF
var walk_distance=0.
var braking=false
var impact_left=0.
var train_motion_known=false
var train_was_moving=false
var bus_motion_known=false
var bus_was_moving=false
var event_counts={}
const CROSSING_IDS=["crossing_a","crossing_b"]
const CROSSING_RADIUS=18.
const CROSSING_MAX_VERTICAL=3.0
const CROSSING_INTERVAL_WAIT=1.20
const CROSSING_INTERVAL_WALK=.38
var crossing_left=[0.,0.]
var crossing_mode=[-1,-1]

const TRAFFIC_IDS=["traffic","traffic_b"]
# Two bounded spatial voices. A voice keeps its assigned NPC until it
# fades out, so crossing vehicles do not teleport a running sound.
var traffic_voices=[{"id":-1,"gain":0.,"pitch":.68},{"id":-1,"gain":0.,"pitch":.68}]
var surface_core=Image.new()
var surface_outer=Image.new()

func initialize():
	if started:return
	for bus in BUSES:
		if AudioServer.get_bus_index(bus)<0:
			AudioServer.add_bus()
			var index=AudioServer.bus_count-1
			AudioServer.set_bus_name(index,bus)
			AudioServer.set_bus_send(index,"Master")
	for name in Synth.SPECS:banks[name]=Synth.make(name)
	# Reuse existing categorical road/footway raster: nearest samples at 2m.
	# Footway classification is approximate at narrow edges.
	if surface_core.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/network.fm"))==OK:
		surface_core.resize(1024,1008,Image.INTERPOLATE_NEAREST)
	if surface_outer.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/routes.fm"))==OK:
		surface_outer.resize(3200,1920,Image.INTERPOLATE_NEAREST)
	# Eight bounded loops and six reusable positional one-shot sources.
	add_loop("wind","FM_Ambience",80.)
	add_loop("engine","FM_Vehicles",55.)
	add_loop("road","FM_Vehicles",35.)
	add_loop("rail","FM_Vehicles",120.)
	add_loop("traffic","FM_Vehicles",70.,"engine")
	add_loop("traffic_b","FM_Vehicles",70.,"engine")
	add_loop("rail_cabin","FM_Vehicles",45.)
	add_loop("bus_engine","FM_Vehicles",60.)
	for name in ["foot","car_fx","world_fx","train_fx","bus_fx","bus_brake_fx"]:
		var p=AudioStreamPlayer3D.new()
		p.bus="FM_Effects"
		p.unit_size=8.
		p.max_distance=50.
		add_child(p)
		emitters[name]=p
	# Two bounded Rubikova pedestrian-source voices, only near the upper
	# signals. They never replay a stale cue when the map/menu closes.
	for name in CROSSING_IDS:
		var p=AudioStreamPlayer3D.new()
		p.bus="FM_Effects";p.unit_size=3.;p.max_distance=CROSSING_RADIUS
		add_child(p);emitters[name]=p
	var ui=AudioStreamPlayer.new()
	ui.bus="FM_Effects"
	add_child(ui)
	emitters["ui"]=ui
	started=true
	set_volume(volume)

func add_loop(name,bus,distance,clip=""):
	var p=AudioStreamPlayer3D.new()
	p.bus=bus
	p.unit_size=12.
	p.max_distance=distance
	p.stream=banks[name if clip.is_empty() else clip]
	p.volume_db=-80.
	add_child(p)
	emitters[name]=p

func set_volume(v:float):
	volume=clampf(v,0.,1.)
	for bus in BUSES:
		var i=AudioServer.get_bus_index(bus)
		if i<0:continue
		AudioServer.set_bus_volume_db(i,linear_to_db(maxf(volume,.0001)))
		AudioServer.set_bus_mute(i,muted or (paused and not (keep_effects and bus=="FM_Effects")) or volume==0.)

func toggle_mute():
	muted=not muted
	set_volume(volume)
	return muted

func set_paused(value:bool,allow_effects=false):
	if paused==value and keep_effects==allow_effects:return
	paused=value
	keep_effects=allow_effects
	for name in ["wind","engine","road","rail","traffic","traffic_b","rail_cabin","bus_engine","foot","car_fx","world_fx","train_fx","bus_fx","bus_brake_fx"]:
		if emitters.has(name):emitters[name].stream_paused=value
	if value:
		previous=Vector3.INF
		reset_crossings()
	set_volume(volume)

func loop(name,point,gain,pitch):
	var p:AudioStreamPlayer3D=emitters[name]
	p.position=point
	p.pitch_scale=clampf(pitch,.45,2.4)
	p.volume_db=linear_to_db(maxf(gain,.0001))
	if gain>.002 and not p.playing:p.play()
	elif gain<=.002 and p.playing:p.stop()

func effect(clip:String,channel:String,point=Vector3.ZERO,gain=.45):
	if not started or not banks.has(clip) or not emitters.has(channel):return
	var p=emitters[channel]
	p.stop()
	p.stream=banks[clip]
	if p is AudioStreamPlayer3D:p.position=point
	p.volume_db=linear_to_db(maxf(.0001,gain))
	p.pitch_scale=1.
	p.play()
	event_counts[clip]=int(event_counts.get(clip,0))+1

func impact(point:Vector3,strength:float):
	if impact_left>0. or strength<3.:return
	impact_left=.35
	effect("bump","car_fx",point,clampf(strength/18.,.18,.44))

func reset_motion():
	gear=1
	engine_pitch=.68
	shift_time=0.
	reset_crossings()
	for i in traffic_voices.size():
		traffic_voices[i]={"id":-1,"gain":0.,"pitch":.68}
		if emitters.has(TRAFFIC_IDS[i]):loop(TRAFFIC_IDS[i],Vector3.ZERO,0.,.68)
	previous=Vector3.INF
	walk_distance=0.
	braking=false
	impact_left=0.
	train_motion_known=false
	train_was_moving=false
	bus_motion_known=false
	bus_was_moving=false

func reset_crossings():
	for i in CROSSING_IDS.size():
		crossing_left[i]=0.;crossing_mode[i]=-1
		if emitters.has(CROSSING_IDS[i]):emitters[CROSSING_IDS[i]].stop()

func update_crossing_audio(dt:float,actor:Vector3,sources:PackedVector3Array,green:bool):
	if not started:return
	if paused or muted or volume<=0. or not actor.is_finite() or not is_finite(dt) or dt<=0.:
		reset_crossings();return
	for i in CROSSING_IDS.size():
		var id=CROSSING_IDS[i]
		var inside=false
		var distance=INF
		if i<sources.size():
			var p=sources[i]
			distance=actor.distance_to(p)
			inside=p.is_finite() and distance<CROSSING_RADIUS and absf(actor.y-(p.y-2.38))<CROSSING_MAX_VERTICAL
		if not inside:
			if crossing_mode[i]!=-1:emitters[id].stop()
			crossing_left[i]=0.;crossing_mode[i]=-1
			continue
		var mode=1 if green else 0
		if crossing_mode[i]!=mode:
			crossing_mode[i]=mode;crossing_left[i]=0.
			emitters[id].stop()
		crossing_left[i]-=dt
		if crossing_left[i]<=0.:
			# One pulse max per frame, no catch-up burst after pausing.
			var interval=CROSSING_INTERVAL_WALK if green else CROSSING_INTERVAL_WAIT
			crossing_left[i]=maxf(0.,crossing_left[i]+interval) if crossing_left[i]>-interval else interval
			var gain=.19*(1.-smoothstep(8.,CROSSING_RADIUS,distance))
			if gain>.002:effect("crossing_walk" if green else "crossing_wait",id,sources[i],gain)

func hard_surface(point:Vector3):
	var core=point.x>=-1070 and point.x<978 and point.z>=-1040 and point.z<976
	var image=surface_core if core else surface_outer
	if image.is_empty():return false
	var x=floori((point.x+1070)/2.)
	var z=floori((point.z+(1040 if core else 1808))/2.)
	if x<0 or z<0 or x>=image.get_width() or z>=image.get_height():return false
	var val=image.get_pixel(x,z).r
	return val>.28 and val<.8

# Candidate dictionaries contain only an ephemeral NPC spawn ID, its
# current simulation position and speed. No external sound or user data.
func update_traffic_mix(dt:float,actor:Vector3,sources:Array,bus_riding:bool):
	if not is_finite(dt) or dt<=0.:return
	var candidates=[];var lookup={}
	for source in sources:
		var p:Vector3=source.pos;var rate=float(source.speed);var id=int(source.id)
		if id<0 or not p.is_finite() or not is_finite(rate) or rate<0.:continue
		var distance=actor.distance_to(p)
		if distance>=70. or lookup.has(id):continue
		var assigned=false
		for voice in traffic_voices:
			if voice.id==id:assigned=true
		var candidate={"id":id,"pos":p,"speed":rate,"distance":distance,"rank":maxf(0.,distance-(8. if assigned else 0.))}
		candidates.append(candidate);lookup[id]=candidate
	candidates.sort_custom(func(a,b):return a.rank<b.rank or (a.rank==b.rank and a.id<b.id))
	if candidates.size()>2:candidates.resize(2)
	var chosen={};var occupied={}
	for c in candidates:chosen[c.id]=c
	for voice in traffic_voices:
		if voice.id>=0:occupied[voice.id]=true
	for i in traffic_voices.size():
		var voice=traffic_voices[i];var target=0.
		if chosen.has(voice.id):
			var c=chosen[voice.id]
			# Spatial attenuation still applies through AudioStreamPlayer3D.
			# A soft outer fade avoids the hard 70m candidate boundary.
			target=(.07 if bus_riding else .13)*(1.-smoothstep(48.,70.,c.distance))
			voice.pitch=move_toward(voice.pitch,.68+minf(c.speed/18.,1.)*.8,dt*1.6)
			emitters[TRAFFIC_IDS[i]].position=c.pos+Vector3.UP*.4
		voice.gain=move_toward(voice.gain,target,dt*(.24 if target>voice.gain else .38))
		if not chosen.has(voice.id) and voice.gain<=.002:
			occupied.erase(voice.id);voice.id=-1;voice.gain=0.
			for c in candidates:
				if occupied.has(c.id):continue
				voice.id=c.id;occupied[c.id]=true
				voice.pitch=.68+minf(c.speed/18.,1.)*.8
				emitters[TRAFFIC_IDS[i]].position=c.pos+Vector3.UP*.4
				break
		var p:AudioStreamPlayer3D=emitters[TRAFFIC_IDS[i]]
		loop(TRAFFIC_IDS[i],p.position,voice.gain,voice.pitch)

func tick(dt:float,actor:Vector3,car_pos:Vector3,car_speed:float,driving:bool,train_pos:Vector3,train_speed:float,traffic_pos:Vector3,traffic_speed:float,run:bool,hard_ground:bool,brake:bool,walking=true,riding=false,bus_active=false,bus_pos=Vector3.ZERO,bus_speed=0.,bus_riding=false,traffic_sources=null):
	if not started:return
	impact_left=maxf(0.,impact_left-dt)
	set_paused(false)
	var rate=absf(car_speed)
	# Gain and pitch respond to the simulation, not keyboard repeat.
	loop("wind",actor+Vector3.UP*2,.08 if riding or bus_riding else .24,1.)
	var motor=emitters.engine
	var motor_clip=banks.electric if electric else banks.engine
	if motor.stream!=motor_clip:motor.stream=motor_clip
	var previous_gear=gear
	if not driving or electric or car_speed<0.:
		gear=1
	else:
		while gear<=SHIFT_UP.size() and rate>=SHIFT_UP[gear-1]:gear+=1
		while gear>1 and rate<SHIFT_UP[gear-2]-1.15:gear-=1
	if previous_gear!=gear:shift_time=.16
	shift_time=maxf(0.,shift_time-dt)
	var ratio=[.29,.155,.099,.071,.053][gear-1]
	var target=.62+rate*ratio
	if electric:target=.54+rate*.076
	engine_pitch=lerpf(engine_pitch,target,1.-exp(-dt*17.))
	var gain=.52-.22*shift_time/.16
	if electric:gain=.29*smoothstep(0.,2.,rate)
	loop("engine",car_pos+Vector3.UP*.65,gain if driving else 0.,engine_pitch)
	loop("road",car_pos,.34*minf(rate/18.,1.) if driving else 0.,.65+minf(rate/20.,1.)*.65)
	var moving=train_speed>.4
	loop("rail",train_pos+Vector3.UP*1.,(.13 if riding else .34) if moving else .035,.55+minf(train_speed/20.,1.)*.8)
	loop("rail_cabin",actor+Vector3.UP*1.1,(.27 if moving else .075) if riding else 0.,.75+minf(train_speed/20.,1.)*.65)
	if train_motion_known and train_was_moving and not moving:
		effect("rail_brake","train_fx",train_pos,.32)
	train_motion_known=true
	train_was_moving=moving
	update_traffic_mix(dt,actor,([{"id":0,"pos":traffic_pos,"speed":traffic_speed}] if traffic_speed>=0. else []) if traffic_sources==null else traffic_sources,bus_riding)
	var bus_moving=bus_speed>.45
	loop("bus_engine",bus_pos+Vector3.UP*.65,(.38 if bus_riding else .24) if bus_active else 0.,.66+minf(bus_speed/9.5,1.)*.82)
	if bus_active and bus_motion_known and bus_was_moving and not bus_moving:effect("bus_brake","bus_brake_fx",bus_pos,.3)
	bus_motion_known=bus_active;bus_was_moving=bus_active and bus_moving
	if driving and brake and not braking and rate>2.:
		effect("brake","car_fx",car_pos,.31)
	braking=brake and driving
	if walking and not driving and previous.is_finite():
		var delta=Vector2(actor.x-previous.x,actor.z-previous.z).length()
		if delta<4.:
			walk_distance+=delta
			var step_size=1.48 if run else 1.04
			if walk_distance>=step_size:
				walk_distance=fmod(walk_distance,step_size)
				var clip=("run_hard" if hard_ground else "run_soft") if run else ("step_hard" if hard_ground else "step_soft")
				effect(clip,"foot",actor,.31 if run else .24)
		else:walk_distance=0.
	elif driving or not walking:walk_distance=0.
	previous=actor


func shutdown():
	if not started:return
	for p in emitters.values():
		if not is_instance_valid(p):continue
		p.stream_paused=false
		p.stop()
		p.stream=null
	banks.clear()
	emitters.clear()
	started=false

func _exit_tree():
	shutdown()
