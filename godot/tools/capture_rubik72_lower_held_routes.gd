extends SceneTree
# Current main-scene actual floor at nearest known route points, not a route proxy.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik72_lower_held_route_queries.json"))
	var focus=Vector3.INF;var total=0;var misses=0
	for r in data.rows:
		for s in r.samples:
			var p=Vector3(s.xyz[0],s.xyz[1],s.xyz[2])
			if focus.distance_to(p)>5.:
				g.prioritize(p);await physics_frame;await physics_frame;focus=p
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.8,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
			if hit.is_empty():
				s.hitY=null;s.delta=null;misses+=1
			else:
				s.hitY=hit.position.y;s.delta=float(s.planeY)-hit.position.y;s.collider=String(hit.collider.name)
	var out=FileAccess.open("user://rubik72_lower_held_route_physical.json",FileAccess.WRITE);out.store_string(JSON.stringify(data))
	print("HELD ROUTE PHYSICAL ",data.rows.size()," triangles ",total," rays ",misses," misses")
	quit()
