extends SceneTree
# Actual main-scene top and outside ramp support. Sample actual surfaces
# and original terrain on the exterior away from existing inner guardrails.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik75_outer_ramp_edges.json"))
	var focus=Vector3.INF;var total=0;var misses=0
	var n=Vector3(data.normal[0],0,data.normal[1])
	for row in data.rows:
		var edge=Vector3(row.edgeXZ[0],row.edgeY,row.edgeXZ[1])
		if focus.distance_to(edge)>7.:g.prioritize(edge);await physics_frame;await physics_frame;focus=edge
		row.samples=[]
		for d in [-1.,-.5,-.2,0.,.1,.2,.4,.75,1.,1.5,2.,3.,4.,5.,6.,8.]:
			var p=edge+n*float(row.side)*d
			var base=g.ground(p.x,p.z)
			var top=maxf(p.y+2.,base+1.)
			var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,top,p.z),p-Vector3.UP*10.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
			if h.is_empty():row.samples.append({"d":d,"ground":base,"y":null});misses+=1
			else:row.samples.append({"d":d,"ground":base,"y":h.position.y,"collider":String(h.collider.name)})
	var out=FileAccess.open("user://rubik75_outer_ramp_support.json",FileAccess.WRITE);out.store_string(JSON.stringify(data))
	print("OUTER RAMP SUPPORT ",data.rows.size()," sections ",total," physical rays ",misses," missed")
	quit()
