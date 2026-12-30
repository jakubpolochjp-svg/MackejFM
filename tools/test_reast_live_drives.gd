extends SceneTree
# Diagnostic driver follows real derived vehicle lanes in the extension
# while the shared NPC simulation is active. Uses normal motion and physics.
func _init():call_deferred("run")
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):
			var hz=int(arg.get_slice("=",1))
			assert(hz in [30,60])
			Engine.physics_ticks_per_second=hz
	var dt=1./Engine.physics_ticks_per_second
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	var profile="--profile-headless" in OS.get_cmdline_user_args()
	var low="--economy" in OS.get_cmdline_user_args()
	game.quality(low)
	game.terrain_prefetch_enabled=not ("--no-terrain-prefetch" in OS.get_cmdline_user_args())
	var timings=PackedInt64Array()
	var resident_peak=0
	var building_peak=0
	var tree_peak=0
	assert(game.reast_population.ready)
	var contacts=0
	var peak=0
	var total=0
	var yielding=0
	var fails=0
	for full in game.reast_population.vehicle_routes:
		var route=full.slice(300,800)
		game.reset()
		game.life.anchor=Vector3.INF
		var car=game.car
		car.position=route[0]+Vector3.UP*.15
		var forward=route[5]-route[0]
		car.rotation.y=atan2(-forward.x,-forward.z)
		game.prioritize(car.position)
		game.player.position=car.position+car.basis.x*2
		game.interact()
		var progress=0
		var stuck=0
		var worst=0.
		var old_total=contacts
		for i in range(route.size()*50):
			await physics_frame
			var start_us=Time.get_ticks_usec()
			game.stream(car.position)
			game.train.tick(dt)
			game.local_life(dt)
			var first_us=Time.get_ticks_usec()-start_us
			peak=maxi(peak,game.life.vehicles.size())
			var p=car.position
			var distance=INF
			var last=progress
			for j in range(maxi(0,progress-2),mini(progress+8,route.size())):
				var d=Vector2(p.x-route[j].x,p.z-route[j].z).length()
				if d<distance:distance=d;progress=j
			worst=maxf(worst,distance)
			if progress>=route.size()-4:break
			stuck=stuck+1 if last==progress else 0
			if distance>2.8 or stuck>30./dt or not game.driving:
				print("BLOCK route ",total," progress ",progress," pos ",p," dev ",distance," speed ",game.speed," yaw ",car.rotation.y," floor ",car.is_on_floor()," wall ",car.is_on_wall()," wet ",game.wet_at(car.position))
				for k in car.get_slide_collision_count():
					var c=car.get_slide_collision(k)
					print("CONTACT ",c.get_collider().get_path()," shape ",c.get_local_shape().shape.get_class()," normal ",c.get_normal()," p ",c.get_position())
				for a in game.life.vehicles:
					var offset=car.to_local(a.root.position)
					if offset.length()<30:
						print("NEAR NPC order ",a.order," offset ",offset," speed ",a.speed," alignment ",a.forward.dot(-car.basis.z)," at ",a.at," route size ",a.route.size())
				break
			var ahead=route[mini(progress+3,route.size()-1)]-p
			var later=route[mini(progress+8,route.size()-1)]-p
			var turn=wrapf(atan2(-ahead.x,-ahead.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var target=lerpf(7.,2.7,smoothstep(.035,.48,bend))
			for a in game.life.vehicles:
				var d=car.to_local(a.root.position)
				var along=-d.z
				if along>0 and along<22. and absf(d.x)<2.1 and absf(d.y)<2.1:
					var safe=maxf(0.,(along-6.5)*.8)
					if safe<target:yielding+=1
					target=minf(safe,target)
			start_us=Time.get_ticks_usec()
			game.motion(dt,clampf((target-game.speed)*.8,-1.,1.),clampf(-turn*3.1,-1.,1.),false,false)
			if profile:
				timings.append(first_us+Time.get_ticks_usec()-start_us)
				var terrain_count=0
				for entry in game.terrain_patches.values():terrain_count+=entry.node.resident.size()
				resident_peak=maxi(resident_peak,terrain_count)
				var building_count=0
				for group in [game.south_buildings,game.west_buildings,game.westnorth_buildings,game.riviera_buildings,game.reast_buildings]:
					building_count+=group.resident.size()
				building_peak=maxi(building_peak,building_count)
				tree_peak=maxi(tree_peak,game.tree_bodies.size())
			for k in car.get_slide_collision_count():
				var c=car.get_slide_collision(k)
				if c.get_collider() is AnimatableBody3D and c.get_collider().collision_layer==2:contacts+=1
		print("REAST LIVE ",progress,"/",route.size()," deviation ",worst," NPC contact ",contacts-old_total)
		if progress<route.size()-4:fails+=1
		total+=progress
	print("REAST LIVE hz ",Engine.physics_ticks_per_second," distance ",total," failures ",fails," peak cars ",peak," yields ",yielding," contacts ",contacts)
	if profile and not timings.is_empty():
		timings.sort()
		var builds=0
		for entry in game.terrain_patches.values():builds+=entry.node.prefetch_builds
		print("HEADLESS CPU active callback microseconds, not rendered FPS: prefetch ",game.terrain_prefetch_enabled," builds ",builds," mode ",("economy" if low else "normal")," samples ",timings.size()," p50 ",timings[int(timings.size()*.5)]," p95 ",timings[int(timings.size()*.95)]," p99 ",timings[int(timings.size()*.99)]," max ",timings[-1]," peak summed terrain ",resident_peak," building ",building_peak," tree groups ",tree_peak)
	if peak==0 or contacts>0:fails+=1
	quit(1 if fails else 0)
