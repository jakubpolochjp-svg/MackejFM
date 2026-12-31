extends SceneTree
# Select only the four physically verified continuous public pedestrian
# journeys. Sample real floor in the current game, never coarse terrain.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik51_walks_qa.json"))
	var out=[];var failures=[];var checked=0
	for w in fixture.journeys:
		var points=[]
		var route=PackedVector3Array()
		var focus=Vector2.INF
		for j in range(w.xz.size()-1):
			var a=Vector2(w.xz[j][0],w.xz[j][1]);var b=Vector2(w.xz[j+1][0],w.xz[j+1][1])
			var n=maxi(2,ceili(a.distance_to(b)/.25))
			for i in range(n+1):
				if j>0 and i==0:continue
				var p=a.lerp(b,float(i)/n)
				if focus.distance_to(p)>10.:g.prioritize(Vector3(p.x,0,p.y));await physics_frame;await physics_frame;focus=p
				var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,5.,p.y),Vector3(p.x,-60.,p.y),5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
				var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
				if hit.is_empty():
					failures.append([w.id,p,"miss"]);continue
				if not route.is_empty() and absf(hit.position.y-route[-1].y)>1.0:failures.append([w.id,p,"jump"])
				route.append(hit.position);points.append([p.x,hit.position.y,p.y]);checked+=1
		out.append({"id":w.id,"points":points})
	var fh=FileAccess.open(OS.get_environment("RUBIK_WALK_CAPTURE"),FileAccess.WRITE)
	fh.store_string(JSON.stringify({"routes":out,"failures":failures}));fh.close()
	print("PEDESTRIAN CAPTURE ",out.size()," actual ray samples ",checked," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if failures.is_empty() else 1)
