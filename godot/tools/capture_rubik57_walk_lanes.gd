extends SceneTree
# Stagger the four closely shared pedestrian journeys into separate
# strips, checking ground and capsule clearance against the actual game.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var stream=FileAccess.open("res://world/rubik57_walk_candidate.fm",FileAccess.READ)
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik57_walk_candidate.json"))
	var out=FileAccess.open(OS.get_environment("RUBIK_WALK_LANES"),FileAccess.WRITE)
	var shape=CapsuleShape3D.new();shape.radius=.27;shape.height=1.65
	var exclude=[g.player.get_rid(),g.car.get_rid()]
	var failures=[];var checked=0;var clearance=0;var worst=0.
	var signs=[-1.,1.,1.,-1.]
	for k in data.routes.size():
		var length=stream.get_32();var src=stream.get_buffer(length*12).to_vector3_array()
		var route=PackedVector3Array();var near=Vector3.INF
		for i in src.size():
			var d=src[mini(i+2,src.size()-1)]-src[maxi(i-2,0)];d.y=0.;d=d.normalized()
			var p=src[i]+Vector3(d.z,0.,-d.x)*.43*signs[k]
			if near.distance_to(p)>8.:g.prioritize(p);await physics_frame;await physics_frame;near=p
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.65,p-Vector3.UP*.8,5,exclude);q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
			if hit.is_empty():
				failures.append([k,i,"miss",p]);route.append(p);continue
			worst=maxf(worst,absf(hit.position.y-p.y))
			p.y=hit.position.y;route.append(p);checked+=1
		for i in route.size()-1:
			for z in [0.,.5,1.]:
				var p=route[i].lerp(route[i+1],z)
				if near.distance_to(p)>8.:g.prioritize(p);await physics_frame;await physics_frame;near=p
				var query=PhysicsShapeQueryParameters3D.new();query.shape=shape;query.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*.91);query.collision_mask=5;query.exclude=exclude
				var hits=g.get_world_3d().direct_space_state.intersect_shape(query,4)
				for h in hits:
					failures.append([k,i,z,"capsule",h.collider.name,p])
				clearance+=1
		out.store_32(route.size());out.store_buffer(route.to_byte_array())
	out.close()
	print("WALK LANE CAPTURE ",checked," capsule samples ",clearance," max floor change ",worst," failures ",failures.size()," examples ",failures.slice(0,20))
	g.queue_free();await process_frame;quit(0 if failures.is_empty() else 1)
