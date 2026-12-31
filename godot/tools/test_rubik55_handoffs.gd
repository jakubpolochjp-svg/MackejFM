extends SceneTree
# Test actual controller transfer N/S across exact common samples; no
# repositioning. Each of six moving cars continues on the existing city loop.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var far=Vector3(7000,0,5000);var fail=[];var checked=0;var max_step=0.
	var ns=g.life.rubik_handoffs.keys().filter(func(idx):return int(g.life.rubik_handoffs[idx].legacyRoute) in [110,147])
	if ns.size()!=6:print("N/S HANDOFF metadata count ",ns.size());quit(1);return
	for idx in ns:
		var h=g.life.rubik_handoffs[idx];var route=g.life.lanes[idx]
		g.life.spawn_car(route,int(h.openAt)-15,idx)
		var a=g.life.vehicles[0];var prev=a.root.position;var switched=false;var continued=0.;var peak=0.
		for tick in hz*40:
			await physics_frame
			var speed=a.speed;g.life.move_car(a,dt,far,far,far)
			var step=a.root.position.distance_to(prev);prev=a.root.position;peak=maxf(peak,step)
			if not a.open_route:
				switched=true;continued+=step
				if continued>25.:break
			if step>maxf(speed,a.speed)*dt+.12:fail.append([idx,"jump",step]);break
		var ok=switched and a.route_index==int(h.legacyRoute) and continued>25.
		print("HANDOFF ",idx-g.life.rubik_route_begin," legacy ",a.route_index," continued ",continued," peak step ",peak," PASS ",ok)
		if ok:checked+=1
		else:fail.append([idx,"no transfer"])
		max_step=maxf(max_step,peak)
		g.life.set_population_enabled(true);g.life.set_population_enabled(false)
	print("HANDOFF MATRIX ",hz," passed ",checked," count ",g.life.rubik_handoff_count," max step ",max_step," failures ",fail)
	g.queue_free();await process_frame
	quit(0 if checked==6 and fail.is_empty() else 1)
