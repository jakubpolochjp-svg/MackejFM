extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var p=Vector3(550,-19,346);g.prepare_still(p);g.prioritize(p);await physics_frame;await physics_frame
	var rows=[]
	for z in range(330,365):
		for step in range(0,81):
			var x=535.+step*.5
			var q=PhysicsRayQueryParameters3D.create(Vector3(x,0,z),Vector3(x,-50,z),5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q)
			if not h.is_empty():rows.append([x,z,h.position.y,str(h.collider.name),h.normal.y,g.ground(x,z)])
	var f=FileAccess.open(OS.get_environment("FM_RUBIK_PROBE"),FileAccess.WRITE);f.store_string(JSON.stringify(rows));f.close()
	print("RUBIK90 SOUTH WALK PROBES ",rows.size())
	g.queue_free();await process_frame;quit()
