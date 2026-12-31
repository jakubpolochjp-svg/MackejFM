extends SceneTree
# Confirm actual repaired shoulder floor at five points per measured station.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik68_west_shoulder_qa.json"))
	var frame=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_west_transition_profiles.json"))
	var origin=Vector2(frame.originXZ[0],frame.originXZ[1]);var axis=Vector2(frame.axis[0],frame.axis[1]);var n=Vector2(frame.normal[0],frame.normal[1])
	var body=g.get_node("RubikWestShoulderSupport")
	var total=0;var newhits=0;var oldhits=0;var max_delta=0.;var fails=[];var focus=Vector3.INF
	for j in range(data.rows.size()-1):
		var r=data.rows[j]
		if r.widthM<.05:continue
		for u in [.1,.3,.5,.7,.9]:
			var xz=origin+axis*r.s+n*(r.outerN-.004-u*r.widthM)
			var yy=r.roadAtWallY*(1.-u)+(r.edgeRoadY-.001)*u
			var p=Vector3(xz.x,yy,xz.y)
			if focus.distance_to(p)>5.:
				g.prioritize(p);await physics_frame;await physics_frame;focus=p
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.15,p-Vector3.UP*.25,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
			if h.is_empty():fails.append([r.s,u,"missing"]);continue
			var err=absf(h.position.y-yy);max_delta=maxf(max_delta,err)
			if err>.05:fails.append([r.s,u,err,String(h.collider.name)])
			elif h.collider==body:newhits+=1
			else:oldhits+=1
	print("WEST SHOULDERS ",total," support probes ",newhits," new ",oldhits," existing same level max delta ",max_delta," failures ",fails)
	quit(0 if fails.is_empty() else 1)
