extends SceneTree
# Confirm both railway bridge side barriers physically stop the actual
# player and the inside walkway remains supported. No fall is simulated
# beyond the rail: test stops if the player reaches the edge.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	g.life.set_population_enabled(false)
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik51_curb_ramps.json"))
	var fail=[];var checked=0;var rays=0
	for r in fixture.bridgeRail.barrierProbes:
		g.reset();g.driving=false;g.prioritize(Vector3(r.edge[0],0,r.edge[1]));await physics_frame
		var inside=Vector3(r.inside[0],r.baseY,r.inside[1]);var outside=Vector3(r.outside[0],r.baseY,r.outside[1])
		var edge=Vector3(r.edge[0],r.baseY,r.edge[1])
		var query=PhysicsRayQueryParameters3D.create(inside+Vector3.UP*.65,inside-Vector3.UP*.85,5,[g.player.get_rid(),g.car.get_rid()]);query.hit_back_faces=true
		var floor_hit=g.get_world_3d().direct_space_state.intersect_ray(query);rays+=1
		var shield=false
		for h in [1.01,1.04,1.07]:
			var q=PhysicsRayQueryParameters3D.create(inside+Vector3.UP*h,outside+Vector3.UP*h,1,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q);rays+=1
			shield=shield or (not hit.is_empty() and hit.collider.name=="RubikLegacyStructures")
		if floor_hit.is_empty() or not shield:
			print("EDGE MISS ",r.side," ",edge," support ",floor_hit," shield ",shield)
			fail.append(str(edge));continue
		g.player.position=floor_hit.position+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
		g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
		var vec=outside-inside;var dir=Vector2(vec.x,vec.z).normalized()
		g.heading=atan2(-vec.x,-vec.z)
		var contacts=0;var maxout=-10.;var minheight=0.
		for i in hz*2:
			await physics_frame
			g.motion(dt,1.,0.,false,false)
			var pos=g.player.position
			maxout=maxf(maxout,Vector2(pos.x-edge.x,pos.z-edge.z).dot(dir))
			minheight=minf(minheight,pos.y-floor_hit.position.y)
			for j in g.player.get_slide_collision_count():
				if g.player.get_slide_collision(j).get_collider().name=="RubikLegacyStructures":contacts+=1
			if maxout>.02 or minheight<-.3:break
		var ok=contacts>0 and maxout<=.02 and minheight>-.3 and g.player.is_on_floor()
		print("EDGE ",r.side," ",edge," contacts ",contacts," outward ",maxout," drop ",minheight," PASS ",ok)
		if not ok:fail.append(str(edge))
		else:checked+=1
	print("BRIDGE EDGE ",hz," Hz passed ",checked," rays ",rays," failed ",fail)
	g.queue_free();await process_frame
	quit(0 if fail.is_empty() else 1)
