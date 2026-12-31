extends SceneTree
# Every resampled NPC route point must be physically supported on its own
# level. Test positions only; no bypass of the world collider.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var checked=0;var bad=[];var max_delta=0.
	var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik53_traffic_manifest.json"))
	for idx in range(g.life.rubik_route_begin,g.life.rubik_route_end):
		var route=g.life.lanes[idx]
		var near=Vector3.INF;var worst=0.;var count=0
		for p in route:
			if p.distance_to(near)>9.:
				g.prioritize(p);await physics_frame;await physics_frame;near=p
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.60,p-Vector3.UP*.80,5,[g.player.get_rid(),g.car.get_rid()])
			q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
			if hit.is_empty():
				bad.append([idx-g.life.rubik_route_begin,p,"miss"])
			else:
				var delta=absf(hit.position.y-(p.y-.024))
				worst=maxf(worst,delta);max_delta=maxf(max_delta,delta)
				if delta>.18:bad.append([idx-g.life.rubik_route_begin,p,delta])
			checked+=1;count+=1
		print("ROUTE SUPPORT ",manifest.routes[idx-g.life.rubik_route_begin].id," points ",count," worst ",worst)
	print("POP SUPPORT ",checked," max error ",max_delta," failures ",bad.size()," examples ",bad.slice(0,8))
	g.queue_free();await process_frame
	quit(0 if bad.is_empty() else 1)
