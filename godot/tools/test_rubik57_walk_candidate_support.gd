extends SceneTree
# Candidate 0.5m NPC journey samples; real collision support only, not
# activated walkers yet. Verify crossing windows and all ten source IDs.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik57_walk_candidate.json"))
	var stream=FileAccess.open("res://world/rubik57_walk_candidate.fm",FileAccess.READ)
	var checked=0;var bad=[];var covered={};var worst=0.
	for row in data.routes:
		var len=stream.get_32()
		var route=stream.get_buffer(len*12).to_vector3_array()
		var near=Vector3.INF
		assert(len==int(row.points))
		for pos in route:
			if near.distance_to(pos)>8.:g.prioritize(pos);await physics_frame;await physics_frame;near=pos
			var q=PhysicsRayQueryParameters3D.create(pos+Vector3.UP*.60,pos-Vector3.UP*.80,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
			if hit.is_empty():bad.append([row.id,pos,"miss"])
			else:
				var err=absf(hit.position.y-pos.y);worst=maxf(worst,err)
				if err>.20:bad.append([row.id,pos,err])
			checked+=1
		for c in row.crossings:
			assert(c.enter>0 and c.exit>c.enter and c.stopForward<c.enter and c.stopReverse>c.exit and c.stopReverse<len-1)
			covered[c.id]=true
	print("WALK CANDIDATE SUPPORT ",checked," crossings ",covered.size()," max delta ",worst," failures ",bad.size()," examples ",bad.slice(0,8))
	var ok=checked==767 and covered.size()==10 and bad.is_empty()
	g.queue_free();await process_frame
	quit(0 if ok else 1)
