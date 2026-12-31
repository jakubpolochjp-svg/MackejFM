extends SceneTree
# Actual main-scene roof and side support at every quarter-metre center.
# New geometry only in verified original missing strips, not the road.
func _init():call_deferred("run")
func cast(g,a,b,wall_only=false):
	var excluded=[g.player.get_rid(),g.car.get_rid()]
	if g.streetlights.has_node("RubikSO401SupportedMasts"):excluded.append(g.streetlights.get_node("RubikSO401SupportedMasts").get_rid())
	# Stage67 deliberately installed real rails ahead of the wall. Only
	# horizontal wall-depth probes exclude that body; roof and root rays
	# still test the true live floor. Rail collision has its own test.
	if wall_only and g.has_node("RubikWestEndRails"):excluded.append(g.get_node("RubikWestEndRails").get_rid())
	var q=PhysicsRayQueryParameters3D.create(a,b,5,excluded);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_west_end_wall_qa.json"))
	var frame=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_west_transition_profiles.json"))
	var body=g.get_node("RubikWestEndTransitions");var direction=Vector3(frame.normal[0],0,frame.normal[1])
	var failures=[];var checked=0;var tapered_terrain=0;var max_delta=0.;var side_count=0;var side_miss=[]
	for w in data.walls:
		var old=Vector3.INF;var sign_=1. if w.wall=="R2" else -1.
		for r in w.centerStations:
			var p=Vector3(r.centerXZ[0],r.topY,r.centerXZ[1])
			if old.distance_to(p)>5.:
				g.prioritize(p);await physics_frame;await physics_frame;old=p
			var h=cast(g,p+Vector3.UP*.3,p-Vector3.UP*.15)
			if h.is_empty():
				failures.append([w.wall,r.stationM,"cap miss"])
			elif h.collider!=body:
				# At the two almost zero-width end tips, the pre-existing
				# terrain intentionally covers the 10mm buried wedge.
				var err=absf(h.position.y-p.y)
				if r.topY-r.baseY<=.06 and err<=.04:tapered_terrain+=1;max_delta=maxf(max_delta,err)
				else:failures.append([w.wall,r.stationM,"cap",String(h.collider.name),err])
			else:
				checked+=1;max_delta=maxf(max_delta,absf(h.position.y-p.y))
			if r.topY-r.baseY>.2:
				var a=p+direction*sign_*2.0
				a.y=(r.topY+r.baseY)*.5
				var b=a-direction*sign_*2.4
				var hit=cast(g,a,b,true)
				if not hit.is_empty() and hit.collider==body:side_count+=1
				else:
					side_miss.append([w.wall,r.stationM,String(hit.collider.name) if not hit.is_empty() else "miss",r.topY-r.baseY])
					if hit.is_empty() or String(hit.collider.name)!="RubikLegacyStructures":failures.append([w.wall,r.stationM,"side gap"])
	# Both held lamp roots now have real physical support on the actual new visible wall.
	var lamps=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik60_lighting_design.json"))
	var roots=[]
	for r in lamps.records:
		if int(r.id) not in [12,17]:continue
		var p=Vector3(r.xz[0],0,r.xz[1]);g.prioritize(p);await physics_frame;await physics_frame
		var h=cast(g,p+Vector3.UP*2.,p-Vector3.UP*50.)
		if h.is_empty() or h.collider!=body:failures.append([r.id,"new root"])
		else:
			var yy=h.position.y;var points=0;var maxspan=0.
			for i in 8:
				var t=i*TAU/8.;var q=Vector3(p.x+cos(t)*.14,yy,p.z+sin(t)*.14)
				var hit=cast(g,q+Vector3.UP*.2,q-Vector3.UP*.2)
				if not hit.is_empty() and hit.collider==body:
					points+=1;maxspan=maxf(maxspan,absf(hit.position.y-yy))
			roots.append({"id":r.id,"y":yy,"ringSupport":points,"maxRingDeviation":maxspan})
			if points!=8:failures.append([r.id,"root ring",points])
	print("WEST END QA roof ",checked," terrain taper ",tapered_terrain," max ",max_delta," side hits ",side_count," side occluded/miss ",side_miss," roots ",roots," failures ",failures)
	var out=FileAccess.open("user://rubik63_new_root_support.json",FileAccess.WRITE);out.store_string(JSON.stringify(roots))
	quit(0 if failures.is_empty() else 1)
