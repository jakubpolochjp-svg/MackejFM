extends SceneTree
# Diagnostic only: C401.02 circle candidates, actual upper surface and clearance.
func _init():call_deferred("run")
func min_dist(points,p):
	var best=INF
	for i in range(points.size()-1):
		var a:Vector3=points[i];var b:Vector3=points[i+1]
		if maxf(a.y,b.y)<p.y-1.0 or minf(a.y,b.y)>p.y+1.0:continue
		var av=Vector2(a.x,a.z);var bv=Vector2(b.x,b.z);var q=Vector2(p.x,p.z)
		best=minf(best,q.distance_to(Geometry2D.get_closest_point_to_segment(q,av,bv)))
	return best
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik77_signal_candidates.json"))
	var signals=g.get_node("RubikSignals");var report=[]
	var exclusion=[g.player.get_rid(),g.car.get_rid()]
	for s in signals.get_children():
		var body=s.get_node_or_null(NodePath("RubikMast_"+str(s.name)))
		if body!=null:exclusion.append(body.get_rid())
	for a in data.candidates:
		var p=Vector3(a.xz[0],-16.,a.xz[1])
		g.prioritize(p);await physics_frame;await physics_frame
		var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*3.,p-Vector3.UP*5.,5,exclusion);q.hit_back_faces=true
		var h=g.get_world_3d().direct_space_state.intersect_ray(q)
		if h.is_empty():report.append({"seq":a.cadVectorSeq,"miss":true});continue
		p=h.position
		var hits=0;var max_delta=0.;var supports={}
		for i in range(8):
			var angle=float(i)*TAU/8.
			var at=p+Vector3(cos(angle)*.085,0.,sin(angle)*.085)
			var r=PhysicsRayQueryParameters3D.create(at+Vector3.UP*.45,at-Vector3.UP*.45,5,exclusion);r.hit_back_faces=true
			var foot=g.get_world_3d().direct_space_state.intersect_ray(r)
			if not foot.is_empty():
				hits+=1;max_delta=maxf(max_delta,absf(foot.position.y-p.y));supports[str(foot.collider.name)]=int(supports.get(str(foot.collider.name),0))+1
		var vehicle=INF;var vindex=-1;var pedestrian=INF;var pindex=-1
		for i in range(g.life.lanes.size()):
			var d=min_dist(g.life.lanes[i],p)
			if d<vehicle:vehicle=d;vindex=i
		for i in range(g.life.paths.size()):
			var d=min_dist(g.life.paths[i],p)
			if d<pedestrian:pedestrian=d;pindex=i
		var nearest=""
		var dist=INF
		for s in signals.get_children():
			var d=Vector2(s.position.x-p.x,s.position.z-p.z).length()
			if d<dist:dist=d;nearest=str(s.name)
		var row={"seq":a.cadVectorSeq,"position":[p.x,p.y,p.z],"floorHits":hits,"maxFloorDeltaM":max_delta,"supports":supports,"vehicleRouteDistanceM":vehicle,"vehicleLaneIndex":vindex,"pedestrianRouteDistanceM":pedestrian,"pedestrianPathIndex":pindex,"nearestExistingMast":nearest,"nearestDistanceM":dist}
		report.append(row);print("DESIGN MAST AUDIT ",row)
	var out=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE)
	out.store_string(JSON.stringify({"source":"Actual stage76 upper-surface and clearance diagnostic of public C401.02 outline candidates. Not installation or as-built proof.", "rows":report},"\t"))
	g.queue_free();await process_frame;quit()
