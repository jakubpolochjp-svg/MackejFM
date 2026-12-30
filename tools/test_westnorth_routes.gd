extends SceneTree
# Diagnostic driver follows real source road centre lines, using normal
# city movement/steering. The player and NPC game logic are untouched.
func _init():call_deferred("run")
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):
			var hz=int(arg.get_slice("=",1))
			assert(hz in [30,60])
			Engine.physics_ticks_per_second=hz
	var dt=1./Engine.physics_ticks_per_second
	print("PHYSICS_HZ ",Engine.physics_ticks_per_second)
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.south_ready and game.westnorth_ready and game.west_ready)
	var doc=JSON.parse_string(FileAccess.get_file_as_string("res://tools/westnorth_routes.json"))
	assert(doc.sourceSHA256==game.westnorth.source_sha)
	var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://world/patches/westnorth14/surface/manifest.json"))
	assert(doc.worldSourceSHA256==manifest.worldSourceSHA256)
	var travelled=0
	var reports={}
	for row in doc.routes:
		var wanted=""
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("--route="):wanted=arg.get_slice("=",1)
		if not wanted.is_empty() and row.id!=wanted:continue
		for reverse in ([false] if row.oneway else [false,true]):
			var route=PackedVector3Array()
			for v in row.points:route.append(Vector3(v[0],game.ground(v[0],v[1]),v[1]))
			if reverse:route.reverse()
			game.reset()
			var car=game.car
			car.position=route[0]+Vector3.UP*.15
			var forward=route[5]-route[0]
			car.rotation.y=atan2(-forward.x,-forward.z)
			game.prioritize(car.position)
			game.player.position=car.position+car.basis.x*2
			game.interact()
			var progress=0
			var stuck=0
			var max_dev=0.
			var grounded=0
			var frames=0
			var collisions=0
			var floor_wall_flags=0
			var code=row.id+("_return" if reverse else "_forward")
			var trace=[]
			for i in range(route.size()*30):
				await physics_frame
				game.stream(car.position)
				var p=car.position
				var distance=INF
				var last=progress
				for j in range(maxi(0,progress-2),mini(progress+8,route.size())):
					var d=Vector2(p.x-route[j].x,p.z-route[j].z).length()
					if d<distance:distance=d;progress=j
				max_dev=maxf(max_dev,distance)
				if progress>=route.size()-3:break
				stuck=stuck+1 if last==progress else 0
				if distance>2.8 or stuck>4./dt or not game.driving:
					print("BLOCK ",code," progress ",progress," pos ",p," dev ",distance," speed ",game.speed)
					break
				var ahead=route[mini(progress+4,route.size()-1)]-p
				var later=route[mini(progress+10,route.size()-1)]-p
				var turn=wrapf(atan2(-ahead.x,-ahead.z)-car.rotation.y,-PI,PI)
				var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
				var target=lerpf(9.,3.5,smoothstep(.04,.55,bend))
				var lo=maxi(0,progress-3)
				var hi=mini(progress+5,route.size()-1)
				var grade=absf(route[hi].y-route[lo].y)/maxf(1.,hi-lo)
				# Slow on steep grade, just as a cautious driver would; real
				# car body and collider remain unchanged.
				target=minf(target,lerpf(9.,3.4,smoothstep(.10,.23,grade)))
				game.motion(dt,clampf((target-game.speed)*.8,-1.,1.),clampf(-turn*2.7,-1.,1.),false,false)
				frames+=1
				if car.is_on_floor():grounded+=1
				var side_contact=false
				for k in car.get_slide_collision_count():
					var c=car.get_slide_collision(k)
					# Godot can report is_on_wall when all exposed slide normals
					# are almost vertical across triangle seams. Distinguish it
					# from meaningful side impact just as city.motion does.
					if absf(c.get_normal().y)<.69 or game.westnorth_buildings.resident.values().has(c.get_collider()) or game.west_buildings.resident.values().has(c.get_collider()) or game.south_buildings.resident.values().has(c.get_collider()):
						side_contact=true
						print("SIDE CONTACT ",code," progress ",progress," ",c.get_collider().get_path()," local shape ",c.get_local_shape().shape.get_class()," normal ",c.get_normal()," p ",c.get_position())
				if side_contact:collisions+=1
				elif car.is_on_wall():floor_wall_flags+=1
				if i%maxi(1,roundi(.1/dt))==0:trace.append([car.position.x,car.position.y,car.position.z])
			print("ROUTE ",code," ",progress,"/",route.size()," deviation ",max_dev," side contact frames ",collisions," terrain wall flags ",floor_wall_flags," grounded ",grounded,"/",frames)
			reports[code]={"progress":progress,"length":route.size(),"deviation":max_dev,"contactFrames":collisions,"terrainWallFlags":floor_wall_flags,"groundedFrames":grounded,"frames":frames,"trace":trace}
			travelled+=progress
	var bad=0
	for r in reports.values():
		if r.progress<r.length-3 or r.contactFrames>0 or r.deviation>2.8 or r.groundedFrames<r.frames*.97:bad+=1
	if OS.get_environment("WESTNORTH_TRACE")!="":
		var out=FileAccess.open(OS.get_environment("WESTNORTH_TRACE"),FileAccess.WRITE)
		out.store_string(JSON.stringify(reports));out.close()
	print("WESTNORTH ROUTES progress m ",travelled," of ",reports.size()," tests, failed ",bad)
	quit(1 if bad else 0)
