extends SceneTree
# Physical player approach from safe road side, never beyond the barrier.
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
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik70_original_edges.json"))
	var n=Vector3(data.normal[0],0,data.normal[1])
	var failures=[];var checked=0
	for r in data.rows:
		var outward=n*float(r.side)
		var edge=Vector3(r.edgeXZ[0],r.baseY,r.edgeXZ[1])
		g.reset();g.driving=false;g.prioritize(edge);await physics_frame;await physics_frame
		var start=edge+outward*float(r.startDistanceM)
		var floor=cast(g,start+Vector3.UP*.8,start-Vector3.UP*.8)
		if floor.is_empty():failures.append([r.s,r.side,"start gap"]);continue
		# Prove the existing visible upper rail is a real solid at a cross-section;
		# the lower visible raised coping can stop a walking player before it.
		var beam_hits=0
		for h in [.56,.60,.64,1.04,1.07,1.10]:
			var center=edge+Vector3.UP*h
			var beam=cast(g,center+outward*.34,center-outward*.34)
			if not beam.is_empty() and String(beam.collider.name)=="RubikLegacyStructures":beam_hits+=1
		var rail_ray_count=beam_hits
		g.player.position=floor.position+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
		g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
		g.heading=atan2(outward.x,outward.z)
		var contacts=0;var coping_contacts=0;var maxout=-10.;var minheight=0.;var contact_names={}
		for j in hz*2:
			await physics_frame;g.motion(dt,1.,0.,false,false)
			var p=g.player.position
			maxout=maxf(maxout,(p-edge).dot(-outward))
			minheight=minf(minheight,p.y-floor.position.y)
			for k in g.player.get_slide_collision_count():
				var hit_body=g.player.get_slide_collision(k).get_collider()
				contact_names[String(hit_body.name)]=true
				if String(hit_body.name)=="RubikLegacyStructures":contacts+=1
				elif String(hit_body.name)=="RubikOriginalSupport8" and absf(g.player.get_slide_collision(k).get_normal().dot(Vector3.UP))<.75:coping_contacts+=1
			if maxout>.02 or minheight<-.3:break
		var ok=(contacts>0 or coping_contacts>0) and rail_ray_count>0 and maxout<=.02 and minheight>-.3 and g.player.is_on_floor()
		print("ORIGINAL BARRIER ",r.s," side ",r.side," rail contacts ",contacts," coping side contacts ",coping_contacts," rail ray ",rail_ray_count," outward ",maxout," drop ",minheight," names ",contact_names.keys()," PASS ",ok)
		if ok:checked+=1
		else:failures.append([r.s,r.side,contacts,coping_contacts,rail_ray_count,maxout,minheight,contact_names.keys()])
	print("ORIGINAL BARRIER MATRIX ",hz," passed ",checked," of ",data.rows.size()," failures ",failures)
	quit(0 if failures.is_empty() else 1)
