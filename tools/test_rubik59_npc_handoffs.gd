extends SceneTree
# Candidate 8 E/W route continuations, actual NPC movement and exact
# transfer to old loop indices. Does not enable the new routes in game.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var life=g.life;life.rubik_signal_enabled=false
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik59_handoff_candidates.json"))
	var file=FileAccess.open("res://world/rubik59_traffic.fm",FileAccess.READ)
	var base_file=FileAccess.open("res://world/rubik55_traffic.fm",FileAccess.READ)
	var far=Vector3(7000,0,5000);var fail=[];var transferred=0;var traveled=0.;var support=0;var worst=0.;var max_step=0.
	for i in data.routes.size():
		var length=file.get_32();var route=file.get_buffer(length*12).to_vector3_array()
		var old_length=base_file.get_32();var old=base_file.get_buffer(old_length*12).to_vector3_array()
		var row=data.routes[i];var h=row.handoff
		if h==null or not h.has("tailLengthM"):continue
		var idx=life.rubik_route_begin+i
		assert(route.size()>old.size()+500)
		for j in range(old.size()-4,old.size()):
			assert(old[j].distance_to(route[j])<.00001)
		# Independent collision support along every newly packed tail point.
		var focus=Vector3.INF
		for j in range(old.size()-1,route.size()):
			var p=route[j]
			if p.distance_to(focus)>10.:g.prioritize(p);await physics_frame;await physics_frame;focus=p
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.60,p-Vector3.UP*.80,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
			if hit.is_empty():fail.append([row.id,j,"support"])
			else:
				var err=absf(hit.position.y-(p.y-.024));worst=maxf(worst,err)
				if err>.20:fail.append([row.id,j,err])
			support+=1
		life.lanes[idx]=route;life.rubik_handoffs[idx]=h
		life.spawn_car(route,old.size()-16,idx)
		var a=life.vehicles[0];var previous=a.root.position;var distance=0.;var before=life.rubik_handoff_count
		var switched=false;var continuation=0.;var near=Vector3.INF
		for t in hz*180:
			await physics_frame
			if near.distance_to(a.root.position)>15.:g.prioritize(a.root.position);await physics_frame;await physics_frame;near=a.root.position
			life.move_car(a,dt,far,far,far)
			var moved=previous.distance_to(a.root.position);previous=a.root.position
			max_step=maxf(max_step,moved);distance+=moved
			if moved>.8 and t>1:fail.append([row.id,"step",moved]);break
			if not a.open_route:
				switched=true;continuation+=moved
				if continuation>25.:break
		var ok=switched and life.rubik_handoff_count==before+1 and a.route_index==int(h.legacyRoute) and continuation>25.
		print("EW NPC ",hz," ",row.id," switched ",switched," route ",a.route_index," continuation ",continuation," distance ",distance," PASS ",ok)
		if ok:transferred+=1;traveled+=distance
		else:fail.append([row.id,"handoff failed",a.at,a.route_index])
		life.set_population_enabled(true);life.set_population_enabled(false)
	print("EW NPC MATRIX ",hz," transferred ",transferred," meters ",traveled," support ",support," max floor delta ",worst," max step ",max_step," failures ",fail.slice(0,12))
	var ok=transferred==8 and fail.is_empty()
	g.queue_free();await process_frame;quit(0 if ok else 1)
