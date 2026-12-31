extends SceneTree
# Actual agents, both directions, every crossing waiting and continuing.
# Explicit green/red fixtures test gate independently of live program.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var l=g.life;var far=Vector3(7000,0,5000);var fail=[];var checked=0;var stops=0;var total=0.;var support=0;var worst=0.
	for idx in l.rubik_walk_rows:
		var row=l.rubik_walk_rows[idx];var route=l.paths[idx]
		for direction in [1,-1]:
			var offset=1 if direction==1 else route.size()-2
			l.spawn_person(route,offset,idx)
			var a=l.walkers[0];a.direction=direction
			var crossed=[];var previous=a.root.position;var near=Vector3.INF;var ray_last=-1
			var waiting=0;var green=false;var cleared=false;var last_at=a.at
			l.rubik_signal_group=0;l.rubik_signal_state=0
			for i in hz*180:
				await physics_frame
				l.elapsed+=dt
				l.move_person(a,dt,far,far)
				var moved=previous.distance_to(a.root.position)
				total+=moved;previous=a.root.position
				if moved>a.cruise*dt+.0005:fail.append([row.id,"jump",moved]);break
				last_at=a.at
				if a.walk_waiting and not green:
					waiting+=1
					if waiting==hz:
						stops+=1;green=true;waiting=0;l.rubik_signal_group=l.RUBIK_WALK_GROUP;l.rubik_signal_state=0
				if a.walk_crossing!="" and not crossed.has(a.walk_crossing):crossed.append(a.walk_crossing)
				if green and a.walk_crossing!="" and not cleared:
					l.rubik_signal_state=2;cleared=true
				if green and cleared and a.walk_crossing=="":
					l.rubik_signal_group=0;l.rubik_signal_state=0;green=false;cleared=false
				var sample=roundi(a.at)
				if sample!=ray_last:
					var p=a.root.position
					if near.distance_to(p)>8.:g.prioritize(p);await physics_frame;await physics_frame;near=p
					var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.60,p-Vector3.UP*.80,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
					var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
					if hit.is_empty():fail.append([row.id,"floor miss",p])
					else:
						var err=absf(hit.position.y-p.y);worst=maxf(worst,err)
						if err>.20:fail.append([row.id,"floor delta",err])
					support+=1;ray_last=sample
				if a.direction!=direction:break
			var ok=crossed.size()==row.crossings.size() and a.direction==-direction and a.walk_crossing==""
			print("WALK ROUTE ",row.id," direction ",direction," crossed ",crossed," PASS ",ok)
			if ok:checked+=1
			else:fail.append([row.id,direction,crossed,a.at])
			l.set_population_enabled(true);l.set_population_enabled(false)
	print("WALK RUNTIME ",hz," routes ",checked," stop-go ",stops," meters ",total," floor samples ",support," max delta ",worst," entries ",l.rubik_walk_entries," exits ",l.rubik_walk_exits," violations ",l.rubik_walk_violations," failures ",fail.slice(0,12))
	var ok=checked==8 and stops==28 and l.rubik_walk_violations==0 and l.rubik_walk_entries.size()==10 and l.rubik_walk_entries==l.rubik_walk_exits and fail.is_empty()
	g.queue_free();await process_frame;quit(0 if ok else 1)
