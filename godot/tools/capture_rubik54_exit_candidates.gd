extends SceneTree
# Full tunnel alignments (all four lanes) and all ten upper movements from
# source ramp endpoints, through centre, to exits. Actual driving physics only.
func _init():call_deferred("run")
func floor_at(g,xz,lower=false,expected=0.):
	# Keep precise lower-level selection in the actual tunnel; east/west
	# outskirts after the separated ramp merge are on the single roadway.
	var tunnel=lower and xz[0]>=310. and xz[0]<=716.
	var a=Vector3(xz[0],expected+1. if tunnel else 5.,xz[1])
	var b=Vector3(xz[0],expected-1. if tunnel else -60.,xz[1])
	var q=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()])
	q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)

func run():
	var hz=60
	var category="car"
	var only=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		if arg.begins_with("--vehicle="):category=arg.get_slice("=",1)
		if arg.begins_with("--route="):only=arg.get_slice("=",1)
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	g.life.set_population_enabled(false)
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik54_exit_candidates.json"))
	var failures=[];var collected=[]
	for r in fixture.routes:
		if only!="" and not r.id.contains(only):continue
		g.reset();await physics_frame
		var route=PackedVector3Array()
		var points=r.xz if r.level=="upper" else r.xyz
		var prev=Vector2.INF
		for p in points:
			var xz=p if r.level=="upper" else [p[0],p[2]]
			var loc=Vector2(xz[0],xz[1])
			if prev.distance_to(loc)>10.:
				g.prioritize(Vector3(loc.x,0,loc.y));await physics_frame;await physics_frame;prev=loc
			var hit=floor_at(g,xz,r.level=="lower",0. if r.level=="upper" else p[1])
			if hit.is_empty():
				print("EXT SUPPORT MISS ",category," ",r.id," ",xz," ground ",g.ground(xz[0],xz[1])," expected ",p);break
			if not route.is_empty() and absf(hit.position.y-route[-1].y)>1.0:
				print("EXT SUPPORT JUMP ",category," ",r.id," ",xz," height ",hit.position.y," previous ",route[-1]," collider ",hit.collider.name);break
			route.append(hit.position)
		if route.size()!=points.size():
			failures.append(category+" "+r.id+" support")
			continue
		var xyz=[]
		for p in route:xyz.append([p.x,p.y+.024,p.z])
		collected.append({"id":r.id,"level":r.level,"points":xyz})
	var out=FileAccess.open(OS.get_environment("RUBIK_ROUTE_CAPTURE"),FileAccess.WRITE)
	out.store_string(JSON.stringify({"routes":collected,"failures":failures}))
	out.close()
	print("CAPTURED ROUTES ",collected.size()," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if failures.is_empty() else 1)
