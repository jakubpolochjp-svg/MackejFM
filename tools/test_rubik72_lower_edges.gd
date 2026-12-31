extends SceneTree
# Real safe-side lower through-road player attempts. Stop on any actual
# drop or crossing; never require an NPC to walk along this road.
func _init():call_deferred("run")
func cast(g,a,b):
	var q=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik72_lower_edges.json"))
	var n=Vector3(data.normal[0],0,data.normal[1])
	var failures=[];var checked=0
	for r in data.rows:
		# Safe side of lower road is toward its axis, opposite upper ramp.
		var inward=n*-float(r.side)
		var edge=Vector3(r.edgeXZ[0],r.baseY,r.edgeXZ[1])
		g.reset();g.driving=false;g.prioritize(edge);await physics_frame;await physics_frame
		var start=edge+inward*float(r.startDistanceM)
		var floor=cast(g,start+Vector3.UP*.7,start-Vector3.UP*1.)
		if floor.is_empty():failures.append([r.s,r.side,"start gap"]);continue
		var beam_hits=0
		for f in [.15,.3,.45,.6,.75,.9]:
			var center=edge+Vector3.UP*(float(r.railTopAboveBaseM)*f)
			var beam=cast(g,center+inward*.4,center-inward*.4)
			if not beam.is_empty() and String(beam.collider.name) in ["RubikLegacyStructures","RubikWestEndRails"]:beam_hits+=1
		g.player.position=floor.position+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
		g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
		g.heading=atan2(inward.x,inward.z)
		var contacts=0;var maxout=-10.;var minheight=0.;var contact_names={}
		for j in hz*2:
			await physics_frame;g.motion(dt,1.,0.,false,false)
			var p=g.player.position
			maxout=maxf(maxout,(p-edge).dot(-inward))
			minheight=minf(minheight,p.y-floor.position.y)
			for k in g.player.get_slide_collision_count():
				var hit_body=g.player.get_slide_collision(k).get_collider()
				contact_names[String(hit_body.name)]=true
				if absf(g.player.get_slide_collision(k).get_normal().dot(Vector3.UP))<.75:contacts+=1
			if maxout>.02 or minheight<-.3:break
		var ok=contacts>0 and beam_hits>0 and maxout<=.02 and minheight>-.3 and g.player.is_on_floor()
		print("LOWER BARRIER ",r.s," side ",r.side," contacts ",contacts," beam rays ",beam_hits," outward ",maxout," drop ",minheight," names ",contact_names.keys()," PASS ",ok)
		if ok:checked+=1
		else:failures.append([r.s,r.side,contacts,beam_hits,maxout,minheight,contact_names.keys()])
	print("LOWER BARRIER MATRIX ",hz," passed ",checked," of ",data.rows.size()," failures ",failures)
	quit(0 if failures.is_empty() else 1)
