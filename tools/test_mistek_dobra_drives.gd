extends SceneTree
# Continuous source-directed drive between central Místek and the road by
# Dobrá station, no teleport during the route. Fixed-step headless QA.
func _init():call_deferred("run")
func run():
	var hz=60;var selected=-1
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		elif arg.begins_with("--direction="):selected=int(arg.get_slice("=",1))
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz
	var dt=1./hz
	var cautious=preload("res://tools/cautious_drive.gd").new()
	var live="--live-traffic" in OS.get_cmdline_user_args()
	var free_drive="--free-drive" in OS.get_cmdline_user_args()
	var sparse="--sparse-traffic" in OS.get_cmdline_user_args()
	assert(not sparse or live)
	assert(not (live and free_drive))
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame;game.busy=true
	if sparse:game.life.set_sparse_traffic(true)
	var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://tools/mistek_dobra.json"))
	var lanes=live or "--lanes" in OS.get_cmdline_user_args()
	var adaptive="--adaptive-lanes" in OS.get_cmdline_user_args()
	var path_name="res://tools/mistek_dobra_adaptive_lanes.fm" if adaptive else ("res://tools/mistek_dobra_lanes.fm" if lanes else "res://tools/mistek_dobra.fm")
	var bytes=FileAccess.get_file_as_bytes(path_name)
	assert(game.south.digest(bytes)==(manifest.adaptiveLanesSHA256 if adaptive else (manifest.lanesSHA256 if lanes else manifest.routeSHA256)))
	var f=FileAccess.open(path_name,FileAccess.READ)
	var reports={};var total=0.;var bad=0
	for index in 2:
		var n=f.get_32();var coords=f.get_buffer(n*8).to_float32_array()
		assert(n==manifest.routes[index].samples and coords.size()==n*2)
		if selected>=0 and selected!=index:continue
		var route=PackedVector3Array()
		for i in n:route.append(Vector3(coords[i*2],0,coords[i*2+1]))
		game.reset()
		if free_drive:game.life.set_population_enabled(false)
		var car=game.car
		game.prioritize(route[0]);car.position=game.on_floor(route[0])+Vector3.UP*.1
		var forward=route[5]-route[0];car.rotation.y=atan2(-forward.x,-forward.z)
		game.player.position=car.position+car.basis.x*2;game.interact()
		assert(game.driving)
		var conflict_samples=[]
		var junction_target=INF
		var progress=0;var stuck=0;var frames=0;var air=0;var side=0;var npc=0;var peak_npc=0;var yield_ticks=0;var worst=0.;var actual=0.;var trace=[];var wall_flags=0
		for tick in range(n*(24 if live else 12)*hz/60):
			await physics_frame
			game.stream(car.position)
			if live or free_drive:
				game.train.tick(dt);game.local_life(dt);peak_npc=maxi(peak_npc,game.life.vehicles.size())
				if free_drive:assert(game.life.vehicles.is_empty() and game.life.walkers.is_empty())
				if sparse:assert(game.life.vehicles.size()<=7 and game.life.walkers.size()<=7)
			var p=car.position;var distance=INF;var last=progress
			for j in range(maxi(0,progress-2),mini(progress+8,n)):
				var d=Vector2(p.x-route[j].x,p.z-route[j].z).length()
				if d<distance:distance=d;progress=j
			worst=maxf(worst,distance)
			if progress>=n-3:break
			stuck=stuck+1 if last==progress else 0
			if distance>6. or stuck>(25. if live else 3.)/dt or not game.driving:
				print("BLOCK ",index," at sample ",progress," car ",p," target ",route[progress]," distance ",distance," speed ",game.speed)
				break
			var ahead=route[mini(progress+5,n-1)]-p
			var later=route[mini(progress+15,n-1)]-p
			var turn=wrapf(atan2(-ahead.x,-ahead.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var target=lerpf(14.,5.,smoothstep(.06,.57,bend))
			if live:
				for a in game.life.vehicles:
					var d=car.to_local(a.root.position);var along=-d.z
					if along>0 and along<22. and absf(d.x)<2.1 and absf(d.y)<2.1:
						var safe=maxf(0.,(along-6.5)*.8)
						if safe<target:yield_ticks+=1
						target=minf(safe,target)
			if live:
				if tick%maxi(1,roundi(.10/dt))==0:
					junction_target=cautious.crossing_limit(game.life,route,progress,car.transform,game.speed,Callable(game,"road_height"))
				if junction_target<target:yield_ticks+=1
				target=minf(target,junction_target)
			game.motion(dt,clampf((target-game.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
			actual+=Vector2(car.position.x-p.x,car.position.z-p.z).length();frames+=1
			if not car.is_on_floor():air+=1
			var touched=false
			for k in car.get_slide_collision_count():
				var c=car.get_slide_collision(k);var other=c.get_collider()
				if other is AnimatableBody3D and other.collision_layer==2:npc+=1
				if absf(c.get_normal().y)<.69:
					touched=true
					if side<8:print("CONTACT ",index," ",progress," ",other.get_path()," normal ",c.get_normal()," at ",c.get_position())
			if touched:side+=1
			elif car.is_on_wall():wall_flags+=1
			if tick%maxi(1,roundi(.5/dt))==0:
				trace.append([car.position.x,car.position.y,car.position.z])
				if live:
					var nearby=[]
					for a in game.life.vehicles:
						if a.root.position.distance_to(car.position)>35.:continue
						var points=[]
						for offset in range(-4,25,2):
							var q=a.sample(a.at+float(offset));points.append([q.x,q.y,q.z])
						nearby.append({"order":a.order,"routeIndex":a.route_index,"at":a.at,"speed":a.speed,"pos":[a.root.position.x,a.root.position.y,a.root.position.z],"forward":[a.forward.x,a.forward.y,a.forward.z],"samples":points,"crossLimit":game.life.crossing_limits.get(a,-1.)})
					conflict_samples.append({"tick":tick,"progress":progress,"speed":game.speed,"target":target,"car":[car.position.x,car.position.y,car.position.z],"yaw":car.rotation.y,"nearby":nearby})
					if npc==0 and stuck<3*hz and conflict_samples.size()>64:conflict_samples.pop_front()
					if conflict_samples.size()>110:conflict_samples.pop_back()
		var end_gap=Vector2(car.position.x-route[-1].x,car.position.z-route[-1].z).length()
		var success=progress>=n-3 and end_gap<4. and npc==0 and side==0
		if not success:bad+=1
		total+=progress
		reports[str(index)]={"progress":progress,"samples":n,"endGap":end_gap,"actualM":actual,"deviation":worst,"air":air,"frames":frames,"sideContactFrames":side,"wallFlags":wall_flags,"npcContacts":npc,"npcPeak":peak_npc,"yieldTicks":yield_ticks,"trace":trace,"conflictSamples":conflict_samples}
		print("DRIVE ",index," ",progress,"/",n," length ",actual," end gap ",end_gap," deviation ",worst," airborne ",air,"/",frames," side ",side," terrain flags ",wall_flags," NPC ",npc," peak ",peak_npc," yield ticks ",yield_ticks)
	var path=OS.get_environment("MISTEK_DOBRA_TRACE")
	if not path.is_empty():
		var out=FileAccess.open(path,FileAccess.WRITE);out.store_string(JSON.stringify(reports));out.close()
	print("MISTEK DOBRA ",total," progressing m, failures ",bad," rate ",hz," traffic ",live," free-drive ",free_drive," sparse ",sparse)
	game.queue_free();await process_frame;quit(1 if bad else 0)
