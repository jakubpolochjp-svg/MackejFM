extends SceneTree
# Confirm actual supported lower road and wall collision at every derived
# seam station, and verify materials applied only to the intended surfaces.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var walls=g.get_node("RubikLegacyStructures/rubik50_structures")
	var fail=[];var counts=[0,0];var support=0;var max_delta=0.;var unmatched=[]
	for i in [0,1,4,5,13]:
		var mat=walls.get_surface_override_material(i)
		if not mat is ShaderMaterial or mat.get_shader_parameter("wall_joint_design")!=(i in [4,5]):fail.append(["material",i])
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik61_joint_probes.json"))
	for r in data.rows:
		var p=Vector3(r.centerXZ[0],r.expectedLowerY,r.centerXZ[1])
		g.prioritize(p);await physics_frame;await physics_frame
		var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.65,p-Vector3.UP*.70,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty():fail.append([r.wall,r.stationM,"floor"]);continue
		support+=1;p.y=hit.position.y
		var direction=Vector3(r.directionXZ[0],0,r.directionXZ[1])
		for i in 2:
			var h=[.5,1.4][i];var o=p+Vector3.UP*h
			var ray=PhysicsRayQueryParameters3D.create(o,o+direction*(r.cadFaceDistanceM+2.5),5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
			var wall=g.get_world_3d().direct_space_state.intersect_ray(ray)
			if wall.is_empty():unmatched.append([r.wall,r.stationM,h,"no hit"]);continue
			counts[i]+=1;var delta=absf(o.distance_to(wall.position)-r.cadFaceDistanceM);max_delta=maxf(max_delta,delta)
			if delta>2.5:fail.append([r.wall,r.stationM,h,delta])
	print("RUBIK JOINTS ",support," floors ",counts," wall rays max design delta ",max_delta," unmatched ",unmatched," failures ",fail)
	quit(0 if fail.is_empty() and support==49 else 1)
