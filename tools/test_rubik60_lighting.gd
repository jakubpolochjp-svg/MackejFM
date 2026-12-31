extends SceneTree
# Actual main scene, exact cap support, shaft contact, bounded night pool.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik60_lighting_support.json"))
	var l=g.streetlights
	var failures=[];var support=0;var hits=0;var max_delta=0.;var visible_peak=0;var high_peak=0
	if FileAccess.file_exists("res://tools/rubik63_lighting_end_extensions.json"):
		var e63=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_lighting_end_extensions.json"))
		data.records.append_array(e63.records);data.fixtureCount+=e63.fixtureCount;data.headCount+=e63.headCount
		data.removedOldGeneric.append_array(e63.removedOldGeneric)
	if FileAccess.file_exists("res://tools/rubik65_lighting_coping_extension.json"):
		var e65=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik65_lighting_coping_extension.json"))
		data.records.append_array(e65.records);data.fixtureCount+=e65.fixtureCount;data.headCount+=e65.headCount
	if l.rubik_design_count!=data.fixtureCount or l.high_heads.size()!=data.headCount or l.count!=4414-data.removedOldGeneric.size():failures.append("runtime counts")
	# Stage71 restores exact previously visual-only coping/shoulder surfaces.
	# Require both currently highest support and pre-existing designated cap,
	# so an unrelated obstacle cannot hide a missing original mast support.
	var restored=[]
	for path in ["RubikOriginalSupport8","RubikOriginalSupport10","RubikHeldAsphaltSupport"]:
		if g.has_node(path):restored.append(g.get_node(path).get_rid())
	var restored_hits=0
	var body=l.get_node("RubikSO401SupportedMasts")
	var model=l.get_node("RubikSO401VisibleMasts")
	if model.multimesh.instance_count!=data.fixtureCount:failures.append("visible count")
	for r in data.records:
		var p=Vector3(r.position[0],r.position[1],r.position[2])
		g.prioritize(p);await physics_frame;await physics_frame
		for i in 8:
			var a=i*TAU/8.;var q=p+Vector3(cos(a),0,sin(a))*.14
			var ray=PhysicsRayQueryParameters3D.create(q+Vector3.UP*.15,q-Vector3.UP*.2,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
			var expected=body if not r.has("supportBody") else g.get_node(r.supportBody)
			if hit.is_empty():failures.append([r.id,"cap",i,"missing"])
			elif hit.collider==expected:
				support+=1;max_delta=maxf(max_delta,absf(hit.position.y-p.y))
			elif hit.collider.get_rid() in restored and absf(hit.position.y-p.y)<=.012:
				var prior=PhysicsRayQueryParameters3D.create(q+Vector3.UP*.15,q-Vector3.UP*.2,5,[g.player.get_rid(),g.car.get_rid()]+restored);prior.hit_back_faces=true
				var previous=g.get_world_3d().direct_space_state.intersect_ray(prior)
				if previous.is_empty() or previous.collider!=expected or absf(previous.position.y-p.y)>.012:
					failures.append([r.id,"cap restored without original",i])
				else:
					support+=1;restored_hits+=1;max_delta=maxf(max_delta,absf(hit.position.y-p.y))
			else:failures.append([r.id,"cap",i,String(hit.collider.name),hit.position.y-p.y])
		var h=Vector3(r.heading[0],0,r.heading[1]).normalized()
		var q=p+Vector3.UP*2.
		var shaft=PhysicsRayQueryParameters3D.create(q+h*.5,q-h*.5,5,[g.player.get_rid(),g.car.get_rid()]);shaft.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(shaft)
		if hit.is_empty() or hit.collider!=body:failures.append([r.id,"shaft"])
		else:hits+=1
		l.update_lights(p-h*4,1.,false)
		var count=0;var high=0
		for a in l.units:
			if a.visible:
				count+=1
				if a.spot_range>25:high+=1
		visible_peak=maxi(visible_peak,count);high_peak=maxi(high_peak,high)
		if high<1 or count>6:failures.append([r.id,"night",count,high])
		l.update_lights(p-h*4,1.,true)
		if l.selected.size()>3:failures.append([r.id,"economy"])
		l.update_lights(p,0.,false)
		for a in l.units:
			if a.visible:failures.append([r.id,"day"])
	print("RUBIK SO401 ",l.rubik_design_count," masts ",l.high_heads.size()," heads ",l.count," ordinary ",support," support of which exact restored ",restored_hits,"; ",hits," shaft max delta ",max_delta," light peak ",visible_peak," high ",high_peak," failures ",failures)
	quit(0 if failures.is_empty() else 1)
