extends SceneTree
# Original isolated north at-grade generic road ribbon only. Exclude its
# actual collision body for the second physical query, without altering the
# scene. Compare actual current top and independent underlying support.
func _init():call_deferred("run")
func cast(g,p,exclude:Array):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.7,p-Vector3.UP*1.1,5,exclude);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var mesh=g.find_child("rubik_adjusted_decks",true,false);assert(mesh!=null)
	var deck=mesh.get_parent() as StaticBody3D;assert(deck!=null)
	var oldexclude=[g.player.get_rid(),g.car.get_rid()]
	var newexclude=oldexclude+[deck.get_rid()]
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_north_deck_candidate.json"))
	var rows=[];var failures=[];var focus=Vector3.INF;var max_delta=0.;var min_delta=INF;var max_top_error=0.;var old_deck_hits=0;var underneath={}
	for i in data.probeTriangles.size():
		var t=data.probeTriangles[i]
		var a=Vector3(t[0][0],t[0][1],t[0][2]);var b=Vector3(t[1][0],t[1][1],t[1][2]);var c=Vector3(t[2][0],t[2][1],t[2][2])
		var samples=[(a+b+c)/3.,a*.70+b*.15+c*.15,b*.70+a*.15+c*.15,c*.70+a*.15+b*.15]
		for j in samples.size():
			var p=samples[j]
			if focus.distance_to(p)>5.:g.prioritize(p);await physics_frame;await physics_frame;focus=p
			var old=cast(g,p,oldexclude);var lower=cast(g,p,newexclude)
			if old.is_empty() or lower.is_empty():failures.append([i,j,"missing",old.is_empty(),lower.is_empty()]);continue
			var delta=old.position.y-lower.position.y;var top_error=absf(old.position.y-p.y)
			max_delta=maxf(max_delta,delta);min_delta=minf(min_delta,delta);max_top_error=maxf(max_top_error,top_error)
			if old.collider==deck:old_deck_hits+=1
			underneath[str(lower.collider.name)]=int(underneath.get(str(lower.collider.name),0))+1
			if delta>.19 or delta<-.02:failures.append([i,j,"drop",delta])
			rows.append({"triangle":i,"sample":j,"xyz":[p.x,p.y,p.z],"oldY":old.position.y,"underY":lower.position.y,"deltaM":delta,"oldDeckHit":old.collider==deck,"underCollider":str(lower.collider.name)})
	var result={"source":"Actual stage80 140 original candidate deck triangles, four actual ray comparisons each with old deck collision body excluded only in second query. No mutation.","checked":rows.size(),"oldDeckHits":old_deck_hits,"maxDeltaM":max_delta,"minDeltaM":min_delta,"maxOldTopErrorM":max_top_error,"underneathBodies":underneath,"failures":failures,"rows":rows}
	var f=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE);f.store_string(JSON.stringify(result,"\t"))
	print("NORTH UNDER DECK SUPPORT ",rows.size()," of 560 actual pairs, old deck hits ",old_deck_hits," underlying max drop ",max_delta," min ",min_delta," top error ",max_top_error," underlying bodies ",underneath," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if rows.size()==560 and failures.is_empty() else 1)
