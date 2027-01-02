extends SceneTree
# Dense actual upper-side shoulder probes from exact original rendered rail
# edge. Never classify lower tunnel as upper shoulder or add an arbitrary lane.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_transition_edges.json"))
	var n=Vector3(data.normal[0],0,data.normal[1]);var rows=[];var old=Vector3.INF
	for r in data.rows:
		if absf(float(r.s))>166.:continue
		var p=Vector3(r.edgeXZ[0],r.baseY,r.edgeXZ[1])
		if old.distance_to(p)>15.:
			g.prepare_still(p);g.prioritize(p);await physics_frame;await physics_frame;old=p
		var outward=n*float(r.side)
		var samples=[]
		for k in range(-8,61):
			var dist=float(k)*.05
			var x=p+outward*dist
			var q=PhysicsRayQueryParameters3D.create(x+Vector3.UP*2.,x-Vector3.UP*7.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q)
			if not h.is_empty():samples.append([dist,h.position.x,h.position.y,h.position.z,h.normal.y,str(h.collider.name)])
			else:samples.append([dist,x.x,null,x.z,0.,"none"])
		rows.append({"s":r.s,"side":r.side,"edge":r.edgeXZ,"baseY":r.baseY,"samples":samples})
	var f=FileAccess.open(OS.get_environment("FM_RUBIK_PROBE"),FileAccess.WRITE);f.store_string(JSON.stringify(rows));f.close()
	print("RUBIK90 RAMP GAP PROBES ",rows.size()," x69")
	g.queue_free();await process_frame;quit()
