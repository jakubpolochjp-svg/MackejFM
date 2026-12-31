extends SceneTree
# Confirm each already visible signal shaft is physically solid.
# Existing refuge omissions stay omitted, no real-world signal-program claim.
func _init():call_deferred("run")
func cast(g,a,b,extra=[]):
	var excepts=[g.player.get_rid(),g.car.get_rid()]+extra
	var r=PhysicsRayQueryParameters3D.create(a,b,5,excepts);r.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(r)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var s=g.get_node("RubikSignals")
	var failures=[];var rays=0;var walks=0;var checked=0;var floor_count=0;var max_delta=0.
	if s.has_node("westRamp") or s.has_node("eastRamp") or s.get_child_count()!=6:failures.append("refuge or count")
	for stand in s.get_children():
		var p:Vector3=stand.position
		var body=stand.get_node_or_null(NodePath("RubikMast_"+str(stand.name)))
		if body==null:failures.append([stand.name,"no physical mast"]);continue
		g.prioritize(p);await physics_frame;await physics_frame
		var valid=true
		for i in range(8):
			var angle=float(i)*TAU/8.
			var dir=Vector3(cos(angle),0.,sin(angle))
			for h in [.25,.9,2.6]:
				var at=p+Vector3.UP*h
				var hit=cast(g,at+dir*.30,at-dir*.10)
				if hit.is_empty() or hit.collider!=body:failures.append([stand.name,"ray",i,h]);valid=false
				else:rays+=1
			var foot_at=p+dir*.085
			var floor=cast(g,foot_at+Vector3.UP*.45,foot_at-Vector3.UP*.45,[body.get_rid()])
			if floor.is_empty():failures.append([stand.name,"floor",i]);valid=false
			else:
				floor_count+=1;var delta=absf(floor.position.y-p.y);max_delta=maxf(max_delta,delta)
				if delta>.025:failures.append([stand.name,"floor delta",delta]);valid=false
		if valid:checked+=1
		# Two perpendicular actual player approaches, for each mast. Choose
		# only supported starts with no other obstructing collision shape.
		for axis in [Vector3.RIGHT,Vector3.BACK]:
			var passed=false
			for sign0 in [1.,-1.]:
				var dir=axis*sign0
				g.reset();g.driving=false;g.prioritize(p);await physics_frame;await physics_frame
				var start=p+dir*.85
				var floor=cast(g,start+Vector3.UP*.5,start-Vector3.UP*.5)
				if floor.is_empty():continue
				g.player.position=floor.position+Vector3.UP*.07
				g.player.velocity=Vector3.ZERO;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
				g.heading=atan2(dir.x,dir.z)
				var hits=0;var crossed=false
				for j in range(hz*2):
					await physics_frame;g.motion(dt,1.,0.,false,false)
					if (g.player.position-p).dot(dir)<-.01:crossed=true;break
					for i in g.player.get_slide_collision_count():
						if g.player.get_slide_collision(i).get_collider()==body:hits+=1
				if hits>0 and not crossed and g.player.is_on_floor():passed=true;break
			print("SIGNAL MAST PLAYER ",stand.name," axis ",axis," PASS ",passed)
			if passed:walks+=1
			else:failures.append([stand.name,"actual player contact",axis])
	print("SIGNAL MAST MATRIX ",hz," masts ",checked," shaft rays ",rays," foot rays ",floor_count," max foot delta ",max_delta," actual player approaches ",walks," refuge omissions 2 failures ",failures)
	g.queue_free();await process_frame
	quit(0 if checked==6 and rays==144 and floor_count==48 and walks==12 and failures.is_empty() else 1)
