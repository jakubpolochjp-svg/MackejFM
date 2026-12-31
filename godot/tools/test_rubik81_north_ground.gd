extends SceneTree
# Current real main-scene north at-grade repair, exact original geometry
# removed only after independent support verification. Check measured
# floor continuity, paint/route y, and actual player crossings both ways.
func _init():call_deferred("run")
func cast(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.8,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var old=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_north_edge_probe.json"))
	var under=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_under_deck_support.json"))
	var proj=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_projection_results.json"))
	var candidates=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_projection_candidates.json"))
	var failures=[];var checked=0;var max_old_step=0.;var max_new_step=0.;var support_count=0;var max_support_delta=0.;var paint_count=0;var traffic_count=0;var max_paint_error=0.;var max_traffic_error=0.;var focus=Vector3.INF
	for s in old.sections:
		var previous_old=INF;var previous_new=INF
		g.prioritize(Vector3((s.left+s.right)*.5,0.,s.z));await physics_frame;await physics_frame
		for r in s.rows:
			var p=Vector3(r[0],r[1],s.z);var h=cast(g,p)
			if h.is_empty():failures.append(["section",s.z,r[0],"miss"]);continue
			if is_finite(previous_old):max_old_step=maxf(max_old_step,absf(r[1]-previous_old))
			if is_finite(previous_new):max_new_step=maxf(max_new_step,absf(h.position.y-previous_new))
			previous_old=r[1];previous_new=h.position.y;checked+=1
	for r in under.rows:
		var p=Vector3(r.xyz[0],r.underY,r.xyz[2])
		if focus.distance_to(p)>5.:g.prioritize(p);await physics_frame;await physics_frame;focus=p
		var h=cast(g,p)
		if h.is_empty():failures.append(["under",r.triangle,r.sample,"miss"]);continue
		var d=absf(h.position.y-r.underY);max_support_delta=maxf(max_support_delta,d);support_count+=1
		if d>.001:failures.append(["under",r.triangle,r.sample,d])
	var paint=g.get_node("rubik50_cad_paint").mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for r in candidates.rows:
		var z=proj.rows[int(r.query)]
		var p:Vector3=paint[int(r.index)] if r.kind=="paint" else g.life.lanes[g.life.rubik_route_begin+int(r.route)][int(r.index)]
		var target=Vector3(r.xyz[0],z.underY,r.xyz[2])
		var e=absf(p.y-(z.underY+(.028 if r.kind=="paint" else .024)))
		if Vector2(p.x,p.z).distance_to(Vector2(target.x,target.z))>.0001 or e>.001:failures.append([r.kind,r.index,"projection",e])
		if r.kind=="paint":paint_count+=1;max_paint_error=maxf(max_paint_error,e)
		else:traffic_count+=1;max_traffic_error=maxf(max_traffic_error,e)
	assert(g.life.rubik_handoffs.size()==14)
	var walks=0;var car_passes=0;var max_walk_drop=0.;var max_car_drop=0.
	# Cross former interior raised ribbons in both directions. Actual floor
	# supported starts inside the outer marked lane edges; no traffic agents.
	for station in [240.,246.,254.]:
		var ss=old.sections.filter(func(x):return is_equal_approx(float(x.z),station))[0]
		var left=float(ss.left)+1.2;var right=float(ss.right)-1.2
		for reverse in [false,true]:
			var a=Vector3(right if reverse else left,-15.,station);var b=Vector3(left if reverse else right,-15.,station)
			var dir=(b-a).normalized()
			g.reset();g.driving=false;g.prioritize(a);await physics_frame;await physics_frame
			var h=cast(g,a);if h.is_empty():failures.append(["walk",station,"start"]);continue
			g.player.position=h.position+Vector3.UP*.08;g.player.velocity=Vector3.ZERO;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			g.heading=atan2(-dir.x,-dir.z)
			for settle in range(int(hz*.5)):
				await physics_frame;g.motion(dt,0.,0.,false,false)
			var contacts=0;var max_drop=0.;var previous=g.player.position.y;var reached=false
			for i in hz*14:
				await physics_frame;g.motion(dt,1.,0.,false,false)
				var p=g.player.position;max_drop=maxf(max_drop,previous-p.y);previous=p.y
				for j in g.player.get_slide_collision_count():
					if absf(g.player.get_slide_collision(j).get_normal().y)<.69:contacts+=1
				if (p-b).dot(dir)>=-.25:reached=true;break
			max_walk_drop=maxf(max_walk_drop,max_drop)
			var ok=reached and contacts==0 and g.player.is_on_floor() and absf(g.player.position.z-station)<.6 and max_drop<.16
			print("NORTH ACTUAL WALK ",hz," z ",station," reverse ",reverse," reached ",reached," contacts ",contacts," max drop ",max_drop," PASS ",ok)
			if ok:walks+=1
			else:failures.append(["walk",station,reverse,contacts,max_drop,g.player.position])
			# Actual slow transverse car motion, same safe road edges.
			g.reset();g.prioritize(a);await physics_frame;await physics_frame
			h=cast(g,a);if h.is_empty():failures.append(["car",station,"start"]);continue
			g.car.position=h.position+Vector3.UP*.15;g.car.rotation.y=atan2(-dir.x,-dir.z)
			g.player.position=g.car.position+g.car.basis.x*2.
			g.interact();if not g.driving:failures.append(["car",station,"entry"]);continue
			await physics_frame
			for settle in range(int(hz*.5)):
				await physics_frame;g.motion(dt,0.,0.,true,false)
			contacts=0;max_drop=0.;previous=g.car.position.y;reached=false
			for i in hz*16:
				await physics_frame;g.motion(dt,clampf((2.3-g.speed)*.80,-1.,1.),0.,false,false)
				var p=g.car.position;max_drop=maxf(max_drop,previous-p.y);previous=p.y
				for j in g.car.get_slide_collision_count():
					if absf(g.car.get_slide_collision(j).get_normal().y)<.69:contacts+=1
				if (p-b).dot(dir)>=-.40:reached=true;break
			max_car_drop=maxf(max_car_drop,max_drop)
			ok=reached and contacts==0 and g.car.is_on_floor() and absf(g.car.position.z-station)<.8 and max_drop<.16
			print("NORTH ACTUAL CAR ",hz," z ",station," reverse ",reverse," reached ",reached," contacts ",contacts," max drop ",max_drop," PASS ",ok)
			if ok:car_passes+=1
			else:failures.append(["car",station,reverse,contacts,max_drop,g.car.position])
	print("NORTH GROUND MATRIX ",hz," section samples ",checked," old adjacent max ",max_old_step," new adjacent max ",max_new_step," actual underlying ",support_count," max delta ",max_support_delta," paint ",paint_count," max error ",max_paint_error," local NPC samples ",traffic_count," max error ",max_traffic_error," exact handoffs ",g.life.rubik_handoffs.size()," actual transverse walks ",walks," cars ",car_passes," walk drop ",max_walk_drop," car drop ",max_car_drop," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if checked>=1100 and max_new_step<.05 and support_count==560 and paint_count==1077 and traffic_count==111 and walks==6 and car_passes==6 and failures.is_empty() else 1)
