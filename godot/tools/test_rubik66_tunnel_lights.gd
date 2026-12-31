extends SceneTree
# Confirm actual fixture/lens transforms and matching physical boxes on the
# exact original wall. The test is not a real graphical camera render.
func _init():call_deferred("run")
func cast(g,a,b,skip=[]):
	var q=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()]+skip);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.prioritize(Vector3(538,-20.56,295));await physics_frame;await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik66_tunnel_lights.json"))
	var node=g.get_node("RubikTunnelLights");var body=node.get_node("RubikTunnelFixtureCollision")
	var failures=[];var checked=0;var base_hits=0;var max_delta=0.;var min_road_clearance=INF
	for r in data.rows:
		var suffix=str(int(r.side))+"_"+str(int(r.index))
		var holder=node.get_node("TL_Holder_"+suffix);var lens=node.get_node("TL_Lens_"+suffix)
		var p=Vector3(r.wall[0],r.wall[1],r.wall[2]);var out=Vector3(r.out[0],r.out[1],r.out[2])
		var target=Vector3(r.holderPosition[0],r.holderPosition[1],r.holderPosition[2])
		var target_lens=Vector3(r.lensPosition[0],r.lensPosition[1],r.lensPosition[2])
		if holder.position.distance_to(target)>.001 or lens.position.distance_to(target_lens)>.001:failures.append([suffix,"positions"])
		var ray=cast(g,p-out*.6,p+out*.4)
		if ray.is_empty() or ray.collider!=body:failures.append([suffix,"visible lamp collision"])
		else:
			var err=absf(p.distance_to(ray.position)-.194);max_delta=maxf(max_delta,err);checked+=1
			if err>.006:failures.append([suffix,"front depth",err])
		var wall=cast(g,p-out*.6,p+out*.4,[body.get_rid()])
		if wall.is_empty() or String(wall.collider.name)!="RubikLegacyStructures" or wall.position.distance_to(p)>.006:failures.append([suffix,"underlying wall"])
		else:base_hits+=1
		min_road_clearance=minf(min_road_clearance,holder.position.y-.09-r.floorY)
	if body.get_child_count()!=24:failures.append(["solid shapes",body.get_child_count()])
	var light_count=0
	for child in node.get_children():
		if child is OmniLight3D:light_count+=1
	if light_count!=6:failures.append(["pool",light_count])
	print("TUNNEL FIXTURES ",checked," actual lens contacts ",base_hits," base wall hits; max front delta ",max_delta," road clearance ",min_road_clearance," solid parts ",body.get_child_count()," pools ",light_count," failures ",failures)
	quit(0 if failures.is_empty() else 1)
