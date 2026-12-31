extends SceneTree
# Two exterior mast positions selected from public C401.02 design symbols,
# not a claimed current as-built survey. Verify actual local support.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var rows=[["southOpp",549.233,306.986,8792],["eastUpperRamp",542.603,269.002,8714]]
	var output=[];var failures=[]
	for row in rows:
		var p=Vector3(row[1],-16.,row[2]);g.prioritize(p);await physics_frame;await physics_frame
		var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*3.,p-Vector3.UP*5.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty():failures.append(row[0]);continue
		output.append({"id":row[0],"position":[p.x,hit.position.y,p.z],"cadVectorSeq":row[3]})
		print("MAST SUPPORT ",row[0]," ",hit.position," collider ",hit.collider.name)
	var f=FileAccess.open(OS.get_environment("RUBIK_SIGNAL_CAPTURE"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"source":"Public C401.02 DPS 09/2018 outlined mast symbols, actual in-game support. As-built exact present positions unverified.","anchors":output,"failures":failures},"\t"))
	g.queue_free();await process_frame;quit(0 if failures.is_empty() else 1)
