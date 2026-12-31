extends SceneTree
# Fixed cross-sections over the local measured upper-deck seam, independent
# of fragmented shoulder edge extrema. Actual upper-level floor only.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var origin=Vector3(538,-17,295)
	var axis=Vector3(.931816916,0,-.362928692)
	var normal=Vector3(.362928692,0,.931816916)
	var rows=[];var old=Vector3.INF
	for si in range(760,1681):
		var s=float(si)*.025
		var p=origin+axis*s
		if old.distance_to(p)>15.:
			g.prepare_still(p);g.prioritize(p);await physics_frame;await physics_frame;old=p
		var samples=[]
		for ni in range(320,501):
			var n=-float(ni)*.025
			var x=p+normal*n
			var q=PhysicsRayQueryParameters3D.create(x+Vector3.UP*2.,x-Vector3.UP*8.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q)
			if not h.is_empty():samples.append([n,h.position.x,h.position.y,h.position.z,h.normal.y,str(h.collider.name)])
			else:samples.append([n,x.x,null,x.z,0.,"none"])
		rows.append({"s":s,"samples":samples})
	var f=FileAccess.open(OS.get_environment("FM_RUBIK_PROBE"),FileAccess.WRITE);f.store_string(JSON.stringify(rows));f.close()
	print("RUBIK90 EAST DENSE PROBES ",rows.size()," x181")
	g.queue_free();await process_frame;quit()
