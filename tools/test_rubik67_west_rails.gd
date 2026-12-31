extends SceneTree
# Actual main-scene blue and lower guardrail physical continuity, and actual
# player attempts from the safe side of the upper road. No NPCs on highway.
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
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik67_west_rail_qa.json"))
	var frame=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik67_west_rail_design.json"))
	var n=Vector3(frame.normal[0],0,frame.normal[1])
	var collider=g.get_node("RubikWestEndRails")
	var failures=[];var newhits=0;var oldhits=0;var barriers=0;var min_allow=0.
	for r in data.rails:
		var old=Vector3.INF
		for i in r.rows.size():
			var p0=r.rows[i]
			var p=Vector3(p0.xz[0],p0.topY,p0.xz[1])
			if old.distance_to(p)>5.:
				g.prioritize(p);await physics_frame;await physics_frame;old=p
			for h in ([.025,.525] if r.kind=="upper" else [.035,.425]):
				var a=p-Vector3.UP*h+n*.3;var b=a-n*.6
				var hit=cast(g,a,b)
				if hit.is_empty():failures.append([r.wall,r.kind,i,"ray gap",h])
				elif hit.collider==collider:newhits+=1
				elif String(hit.collider.name)=="RubikLegacyStructures" and i>=r.rows.size()-2:oldhits+=1
				else:failures.append([r.wall,r.kind,i,"unexpected",String(hit.collider.name)])
		if r.kind!="upper":continue
		# Four sampled non-post locations of actual player boundary tests,
		# starting on upper ramp side. Track movement and stop before crossing.
		var outward=n*(-1 if r.wall=="R2" else 1)
		for f in [.22,.42,.62,.82]:
			var i=int((r.rows.size()-1)*f)
			var r0=r.rows[i]
			var edge=Vector3(r0.xz[0],r0.baseY,r0.xz[1])
			g.reset();g.driving=false;g.prioritize(edge);await physics_frame;await physics_frame
			var start=edge+outward*1.5
			var floor=cast(g,start+Vector3.UP*.8,start-Vector3.UP*.8)
			if floor.is_empty():failures.append([r.wall,i,"player start"]);continue
			g.player.position=floor.position+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
			g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			g.heading=atan2(outward.x,outward.z)
			var contacts=0;var wall_contacts=0;var maxout=-10.;var minheight=0.
			for j in hz*2:
				await physics_frame;g.motion(dt,1.,0.,false,false)
				var p=g.player.position
				maxout=maxf(maxout,(p-edge).dot(-outward))
				minheight=minf(minheight,p.y-floor.position.y)
				for k in g.player.get_slide_collision_count():
					var hit_body=g.player.get_slide_collision(k).get_collider()
					if hit_body==collider:contacts+=1
					elif String(hit_body.name)=="RubikWestEndTransitions":wall_contacts+=1
				if maxout>.02 or minheight<-.3:break
			var ok=(contacts>0 or wall_contacts>0) and maxout<=.02 and minheight>-.3 and g.player.is_on_floor()
			print("WEST UPPER BARRIER ",r.wall," ",i," rail contacts ",contacts," coping contacts ",wall_contacts," outward ",maxout," drop ",minheight," PASS ",ok)
			if ok:barriers+=1
			else:failures.append([r.wall,i,"player barrier",contacts,maxout,minheight])
	print("WEST RAIL MATRIX ",hz," new rays ",newhits," original joint rays ",oldhits," actual barrier tests ",barriers," failures ",failures)
	quit(0 if failures.is_empty() else 1)
