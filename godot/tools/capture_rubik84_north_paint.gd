extends SceneTree
# Capture physical support at every new visual stripe vertex, with no change
# to road geometry/collisions. Point evidence only.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik84_north_paint_candidates.json"))
	var rows=[];var failures=[];var max_delta=0.;var min_height=INF;var max_height=-INF;var focus=Vector3.INF
	for p in data.verticesXZ:
		var x=float(p[0]);var z=float(p[1]);var expected=g.ground(x,z);var pos=Vector3(x,expected,z)
		if focus.distance_to(pos)>4.:g.prioritize(pos);await physics_frame;await physics_frame;focus=pos
		var ray=PhysicsRayQueryParameters3D.create(pos+Vector3.UP*.8,pos-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
		var h=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if h.is_empty():failures.append([p,"miss"]);continue
		var delta=absf(h.position.y-expected);max_delta=maxf(max_delta,delta);min_height=minf(min_height,h.position.y);max_height=maxf(max_height,h.position.y)
		if delta>.08 or h.position.y<-17.5 or h.position.y>-13.:failures.append([p,delta,h.position.y])
		rows.append({"xz":p,"y":h.position.y,"normal":[h.normal.x,h.normal.y,h.normal.z],"collider":String(h.collider.name)})
	var result={"checked":rows.size(),"maxGroundDeltaM":max_delta,"heightRangeM":[min_height,max_height],"rows":rows,"failures":failures}
	var out=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE);out.store_string(JSON.stringify(result,"\t"))
	print("NORTH PAINT SOURCE SUPPORT ",rows.size()," max delta ",max_delta," range ",min_height,"..",max_height," failures ",failures)
	g.queue_free();await process_frame;quit(0 if rows.size()==100 and failures.is_empty() else 1)
