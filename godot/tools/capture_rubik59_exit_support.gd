extends SceneTree
# Follow the exact known lower/upper continuation datum; never select a
# higher crossing or jump to an arbitrary broad terrain level.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik59_east_west_exit_candidates.json"))
	var rows=[];var failures=[];var checked=0
	for r in data.routes:
		var p=Vector3(r.startXYZ[0],r.startXYZ[1]-.024,r.startXYZ[2]);var previous=p
		var focus=Vector3.INF;var pts=[];var max_delta=0.;var floor_fail=false
		for i in r.xz.size():
			var xz=r.xz[i];p=Vector3(xz[0],previous.y,xz[1])
			if p.distance_to(focus)>10.:
				g.prioritize(p);await physics_frame;await physics_frame;focus=p
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.75,p-Vector3.UP*.75,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
			if hit.is_empty():
				failures.append([r.id,i,p,"floor miss"]);floor_fail=true;break
			var delta=absf(hit.position.y-previous.y);max_delta=maxf(max_delta,delta)
			if i>0 and delta>.30:
				failures.append([r.id,i,p,"vertical step",delta,hit.collider.name]);floor_fail=true;break
			previous=hit.position;pts.append([p.x,hit.position.y+.024,p.z]);checked+=1
		rows.append({"id":r.id,"points":pts,"checked":pts.size(),"expected":r.xz.size(),"maxDeltaY":max_delta,"pass":not floor_fail})
		print("EW CANDIDATE ",r.id," floor ",pts.size(),"/",r.xz.size()," max delta ",max_delta," pass ",not floor_fail," end ",previous)
	var file=FileAccess.open(OS.get_environment("RUBIK_EW_CAPTURE"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"routes":rows,"failures":failures}))
	print("EW SUPPORT ",checked," failures ",failures)
	g.queue_free();await process_frame;quit(0 if failures.is_empty() else 1)
