extends SceneTree
# Two real adjacent-lane agents must merge onto one legacy route without
# overlap or permanent mutual blocking. Test spawn at verified old tail.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;var l=g.life;l.set_population_enabled(false);l.rubik_signal_enabled=false
	var far=Vector3(7000,0,5000);var fail=[];var checked=0;var overlap=0
	for pair in [[2,3,854,858,206],[0,1,865,867,237]]:
		var one=l.rubik_route_begin+pair[0];var two=l.rubik_route_begin+pair[1]
		l.spawn_car(l.lanes[one],pair[2]-16,one);l.spawn_car(l.lanes[two],pair[3]-16,two)
		var a=l.vehicles[0];var b=l.vehicles[1];a.cruise=7.6;b.cruise=7.6;a.speed=4.;b.speed=4.
		var old=l.rubik_handoff_count;var max_stall=0;var stall=0;var next_predict=0.
		var last_a=a.root.position;var last_b=b.root.position;var d0=0.;var d1=0.
		for tick in hz*210:
			await physics_frame
			next_predict-=dt
			if next_predict<=0.:
				l.predict_crossings();next_predict=.12
			l.move_car(a,dt,far,far,far);l.move_car(b,dt,far,far,far)
			d0+=last_a.distance_to(a.root.position);d1+=last_b.distance_to(b.root.position);last_a=a.root.position;last_b=b.root.position
			if l.overlaps(a.root.transform,b.root.transform):overlap+=1
			if a.speed<.1 and b.speed<.1:stall+=1
			else:stall=0
			max_stall=maxi(max_stall,stall)
			if not a.open_route and not b.open_route and a.route_index==pair[4] and b.route_index==pair[4] and l.rubik_handoff_count==old+2 and minf(a.at,b.at)>float(l.rubik_handoffs[one].legacyAt)+25.:break
			if stall>hz*25:break
		var ok=not a.open_route and not b.open_route and a.route_index==pair[4] and b.route_index==pair[4] and l.rubik_handoff_count==old+2 and minf(a.at,b.at)>float(l.rubik_handoffs[one].legacyAt)+25. and max_stall<hz*25
		print("EW MERGE PAIR ",hz," ",pair[0],"/",pair[1]," both cleared ",ok," distance ",d0,"/",d1," at ",a.at,"/",b.at," stall ",max_stall," overlap ",overlap)
		if ok:checked+=1
		else:fail.append([pair[0],a.at,b.at,a.speed,b.speed,a.root.position,b.root.position])
		l.set_population_enabled(true);l.set_population_enabled(false)
	print("EW MERGE MATRIX ",hz," pairs ",checked," overlaps ",overlap," failures ",fail)
	g.queue_free();await process_frame;quit(0 if checked==2 and overlap==0 and fail.is_empty() else 1)
