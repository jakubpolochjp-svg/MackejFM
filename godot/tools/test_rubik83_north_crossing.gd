extends SceneTree
# Actual player motion across conservative new visual pavement on already
# existing terrain, both directions, no population, no curb proposals.
func _init():call_deferred("run")
func cast(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.8,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik83_north_transition_qa.json"))
	var failures=[]
	var walks=0;var car_passes=0;var max_walk_drop=0.;var max_car_drop=0.
	# Cross former interior raised ribbons in both directions. Actual floor
	# supported starts inside the outer marked lane edges; no traffic agents.
	for station in [218.,224.,230.]:
		var best=0;var dist=INF
		for j in data.bounds.size():
			var d=absf(float(data.bounds[j][0])-station)
			if d<dist:dist=d;best=j
		var ss=data.bounds[best]
		var left=float(ss[1])+1.2;var right=float(ss[2])-1.2
		for reverse in [false,true]:
			var a=Vector3(right if reverse else left,-15.,station);var b=Vector3(left if reverse else right,-15.,station)
			var dir=(b-a).normalized()
			g.reset();g.driving=false;g.prioritize(a);await physics_frame;await physics_frame
			var h=cast(g,Vector3(a.x,g.ground(a.x,a.z),a.z));if h.is_empty():failures.append(["walk",station,"start"]);continue
			g.player.position=h.position+Vector3.UP*.08;g.player.velocity=Vector3.ZERO;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			g.heading=atan2(-dir.x,-dir.z)
			for settle in range(int(hz*.5)):
				await physics_frame;g.motion(dt,0.,0.,false,false)
			var contacts=0;var max_drop=0.;var previous=g.player.position.y;var reached=false
			for i in hz*14:
				await physics_frame;g.motion(dt,1.,0.,false,false)
				var p=g.player.position;max_drop=maxf(max_drop,previous-p.y);previous=p.y
				for j in g.player.get_slide_collision_count():
					if absf(g.player.get_slide_collision(j).get_normal().y)<.69:contacts+=1
				if (p-b).dot(dir)>=-.25:reached=true;break
			max_walk_drop=maxf(max_walk_drop,max_drop)
			var ok=reached and contacts==0 and g.player.is_on_floor() and absf(g.player.position.z-station)<.6 and max_drop<.16
			print("NORTH TRANSITION ACTUAL WALK ",hz," z ",station," reverse ",reverse," reached ",reached," contacts ",contacts," max drop ",max_drop," PASS ",ok)
			if ok:walks+=1
			else:failures.append(["walk",station,reverse,contacts,max_drop,g.player.position])
			# Actual slow transverse car motion, same safe road edges.
			g.reset();g.prioritize(a);await physics_frame;await physics_frame
			h=cast(g,Vector3(a.x,g.ground(a.x,a.z),a.z));if h.is_empty():failures.append(["car",station,"start"]);continue
			g.car.position=h.position+Vector3.UP*.15;g.car.rotation.y=atan2(-dir.x,-dir.z)
			g.player.position=g.car.position+g.car.basis.x*2.
			g.interact();if not g.driving:failures.append(["car",station,"entry"]);continue
			await physics_frame
			for settle in range(int(hz*.5)):
				await physics_frame;g.motion(dt,0.,0.,true,false)
			contacts=0;max_drop=0.;previous=g.car.position.y;reached=false
			for i in hz*16:
				await physics_frame;g.motion(dt,clampf((2.3-g.speed)*.80,-1.,1.),0.,false,false)
				var p=g.car.position;max_drop=maxf(max_drop,previous-p.y);previous=p.y
				for j in g.car.get_slide_collision_count():
					if absf(g.car.get_slide_collision(j).get_normal().y)<.69:contacts+=1
				if (p-b).dot(dir)>=-.40:reached=true;break
			max_car_drop=maxf(max_car_drop,max_drop)
			ok=reached and contacts==0 and g.car.is_on_floor() and absf(g.car.position.z-station)<.8 and max_drop<.16
			print("NORTH TRANSITION ACTUAL CAR ",hz," z ",station," reverse ",reverse," reached ",reached," contacts ",contacts," max drop ",max_drop," PASS ",ok)
			if ok:car_passes+=1
			else:failures.append(["car",station,reverse,contacts,max_drop,g.car.position])
	print("NORTH TRANSITION CROSSING MATRIX ",hz," actual transverse walks ",walks," cars ",car_passes," walk drop ",max_walk_drop," car drop ",max_car_drop," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if walks==6 and car_passes==6 and failures.is_empty() else 1)
