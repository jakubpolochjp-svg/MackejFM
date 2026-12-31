extends SceneTree
# Every documented stop bar plus each of the four independent lower lanes.
# Tests actual NPC controller braking, ground support, and onward movement.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.life.rubik_signal_enabled=true
	var far=Vector3(7000,0,5000);var fail=[];var checked=0;var lower=0;var support=0
	for idx in g.life.rubik_signal_rows.keys():
		var r=g.life.rubik_signal_rows[idx];var route=g.life.lanes[idx]
		if not r.controlled:
			var start=int(r.spawnBefore)-5
			g.life.spawn_car(route,start,idx)
			var a=g.life.vehicles[0];g.life.rubik_signal_group=0;g.life.rubik_signal_state=2
			for i in hz*12:
				await physics_frame;g.life.move_car(a,dt,far,far,far)
				if a.at>start+25.:break
			var ok=a.at>start+25.
			print("FREE LOWER ",r.id," progress ",a.at-start," PASS ",ok)
			if ok:lower+=1
			else:fail.append([r.id,"lower stopped"])
			g.life.set_population_enabled(true);g.life.set_population_enabled(false)
			continue
		var stop=float(r.stopAt);var line=float(r.lineAt)
		var p=route[int(stop)].lerp(route[int(stop)+1],stop-int(stop))
		g.prioritize(p);await physics_frame;await physics_frame
		var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.6,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty() or absf(hit.position.y-(p.y-.024))>.18:fail.append([r.id,"stop unsupported"])
		else:support+=1
		g.life.spawn_car(route,int(stop)-17,idx);var a=g.life.vehicles[0]
		g.life.rubik_signal_group=(int(r.group)+1)%4;g.life.rubik_signal_state=0
		for i in hz*35:
			await physics_frame;g.life.move_car(a,dt,far,far,far)
		var error=stop-a.at
		var held=error>=-.01 and error<.32 and a.speed<.12 and line-a.at>=2.39
		g.life.rubik_signal_group=int(r.group);g.life.rubik_signal_state=0
		for i in hz*70:
			await physics_frame;g.life.move_car(a,dt,far,far,far)
			if a.at>float(r.exitAt)+1.:break
		var went=a.at>float(r.exitAt)+1.
		print("STOP GO ",r.id," red stop error ",error," remaining to line ",line-stop," advanced ",a.at," exit ",r.exitAt," PASS ",held and went)
		if held and went:checked+=1
		else:fail.append([r.id,held,went])
		g.life.set_population_enabled(true);g.life.set_population_enabled(false)
	print("STOP GO MATRIX ",hz," controlled ",checked," lower ",lower," support ",support," violations ",g.life.rubik_signal_violations," failures ",fail)
	var ok=checked==10 and lower==4 and support==10 and g.life.rubik_signal_violations==0 and fail.is_empty()
	g.queue_free();await process_frame
	quit(0 if ok else 1)
