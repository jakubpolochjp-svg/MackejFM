extends SceneTree
# Ride the existing Frýdek-Místek/Dobrá service in the actual game scene.
# This is a fixed-step functional simulation, not a real timetable or video QA.
func _init():call_deferred("run")
func enter_map_train(game):
	game.busy=false
	game.district.show()
	var event=InputEventKey.new()
	event.physical_keycode=KEY_9
	event.pressed=true
	game._unhandled_input(event)
	game.busy=true
	assert(game.train.riding and not game.district.visible and not game.player.visible)
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	var train=game.train
	var dt=1./60.
	var source=FileAccess.get_file_as_bytes("res://world/service.fm").to_vector3_array()
	assert(train.route==source)
	enter_map_train(game)
	var total=0.
	var max_speed=0.
	var journeys=[]
	for direction in [1,0]:
		var begin=train.distance
		var distance=0.
		var old=begin
		var tick=0
		var checked=0
		var denied=false
		var min_cam=INF
		var max_cam=0.
		while train.destination==direction and tick<60000:
			await physics_frame
			train.tick(dt)
			game.local_life(dt)
			game.journey(dt)
			game.update_city_sound(dt)
			var delta=absf(train.distance-old)
			assert(delta<.45 and train.speed<=22.25 and train.speed>=0.)
			assert((train.distance-old)*(1. if direction==1 else -1.)>=-.0001)
			distance+=delta;old=train.distance;tick+=1
			max_speed=maxf(max_speed,train.speed)
			if tick%60==0:
				var pos=train.point(train.distance)
				assert(game.playable(pos) and game.camera.position.is_finite())
				var gap=game.camera.position.distance_to(pos+Vector3.UP*2.15)
				min_cam=minf(min_cam,gap);max_cam=maxf(max_cam,gap)
				assert(gap>.01 and gap<21.)
				for coach in train.coaches:assert(coach.position.is_finite() and coach.position.distance_to(pos)<10.)
				checked+=1
			if not denied and distance>1400.:
				game.interact()
				assert(train.riding and not game.player.visible,"passenger must not leave moving train")
				denied=true
		assert(train.destination!=direction and train.dwell>0 and train.speed==0.)
		assert(absf(train.distance-train.stations[direction])<.001 and denied and train.riding)
		assert(absf(distance-5282.3445)<.2 and checked>100)
		total+=distance
		journeys.append({"direction":direction,"distance":distance,"simulated_seconds":tick*dt,"checked":checked,"camera_min":min_cam,"camera_max":max_cam})
		game.interact()
		assert(not train.riding and game.player.visible and game.player.collision_layer==1)
		for i in 45:
			game.stream(game.player.position)
			game.motion(dt,0.,0.,false,false)
			await physics_frame
		assert(game.player.is_on_floor(),"station alighting floor")
		assert(train.can_board(game.player.position))
		if direction==1:
			game.interact()
			assert(train.riding and train.destination==0)
	assert(game.train.route==source)
	assert(game.city_sound.event_counts.get("rail_door",0)==4)
	assert(game.city_sound.event_counts.get("rail_brake",0)==2)
	print("PASS complete passenger service ",total,"m, ",journeys," max speed ",max_speed*3.6,"km/h; boarded, denied mid-route exit, alighted both stops")
	quit()
