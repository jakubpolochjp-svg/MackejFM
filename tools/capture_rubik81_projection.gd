extends SceneTree
# Current original runtime, actual terrain/plate physics under the three
# isolated deprecated deck ribbons. No path or marking changes during probe.
func _init():call_deferred("run")
func cast(g,p,exclude:Array):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.9,p-Vector3.UP*1.35,5,exclude);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var deck=g.find_child("rubik_adjusted_decks",true,false).get_parent() as StaticBody3D
	var oldexclude=[g.player.get_rid(),g.car.get_rid()]
	var newexclude=oldexclude+[deck.get_rid()]
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_projection_candidates.json"))
	var rows=[];var failures=[];var max_delta=0.;var min_delta=INF;var focus=Vector3.INF
	for i in data.queries.size():
		var a=data.queries[i];var p=Vector3(a.xz[0],a.expectedY,a.xz[1])
		if focus.distance_to(p)>5.:g.prioritize(p);await physics_frame;await physics_frame;focus=p
		var old=cast(g,p,oldexclude);var lower=cast(g,p,newexclude)
		if old.is_empty() or lower.is_empty():failures.append([i,"missing",old.is_empty(),lower.is_empty()]);continue
		var delta=old.position.y-lower.position.y;max_delta=maxf(max_delta,delta);min_delta=minf(min_delta,delta)
		if delta>.19 or delta<-.02:failures.append([i,"drop",delta])
		rows.append({"query":i,"xz":[p.x,p.z],"oldY":old.position.y,"underY":lower.position.y,"deltaM":delta,"oldDeckHit":old.collider==deck,"underCollider":str(lower.collider.name)})
	var result={"source":"Actual stage80 at-grade underlying physics at every affected pre-existing paint/route XZ, excluding only original deck body for second ray.","checked":rows.size(),"maxUnderlyingDropM":max_delta,"minUnderlyingDropM":min_delta,"failures":failures,"rows":rows}
	var out=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE);out.store_string(JSON.stringify(result,"\t"))
	print("NORTH PROJECTION ",rows.size()," of ",data.queries.size()," actual pairs max drop ",max_delta," min ",min_delta," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if rows.size()==data.queries.size() and failures.is_empty() else 1)
