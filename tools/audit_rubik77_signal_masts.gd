extends SceneTree
# Diagnostic only: existing visual signal poles and their physical support/route clearance.
func _init(): call_deferred("run")
func min_dist(points,p):
	var best=INF
	for i in range(points.size()-1):
		var a:Vector3=points[i];var b:Vector3=points[i+1]
		if maxf(a.y,b.y)<p.y-1.0 or minf(a.y,b.y)>p.y+1.0:continue
		var av=Vector2(a.x,a.z);var bv=Vector2(b.x,b.z);var q=Vector2(p.x,p.z)
		var z=Geometry2D.get_closest_point_to_segment(q,av,bv)
		best=minf(best,q.distance_to(z))
	return best
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik49_qa.json"))
	var signals=g.get_node("RubikSignals");var report=[]
	for s in data.signals:
		var stand=signals.get_node_or_null(NodePath(s.id))
		if stand==null:
			report.append({"id":s.id,"omitted":true});continue
		var p:Vector3=stand.global_position
		g.prioritize(p);await physics_frame;await physics_frame
		var solid=stand.get_node_or_null(NodePath("RubikMast_"+s.id))
		var exclusion=[g.player.get_rid(),g.car.get_rid()]
		if solid!=null:exclusion.append(solid.get_rid())
		var hits=0;var max_delta=0.;var min_delta=INF;var max_signed=-INF;var supports={}
		for i in range(9):
			var angle=float(i)*TAU/8.
			var at=p if i==8 else p+Vector3(cos(angle)*.085,0.,sin(angle)*.085)
			var q=PhysicsRayQueryParameters3D.create(at+Vector3.UP*.45,at-Vector3.UP*.45,5,exclusion)
			q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q)
			if not h.is_empty():
				hits+=1;var delta=h.position.y-p.y;max_delta=maxf(max_delta,absf(delta))
				min_delta=minf(min_delta,delta);max_signed=maxf(max_signed,delta)
				supports[str(h.collider.name)]=int(supports.get(str(h.collider.name),0))+1
		var vehicle=INF;var vindex=-1;var pedestrian=INF;var pindex=-1
		for i in range(g.life.lanes.size()):
			var d=min_dist(g.life.lanes[i],p)
			if d<vehicle:vehicle=d;vindex=i
		for i in range(g.life.paths.size()):
			var d=min_dist(g.life.paths[i],p)
			if d<pedestrian:pedestrian=d;pindex=i
		var row={"id":s.id,"position":[p.x,p.y,p.z],"solid":solid!=null,"floorHits":hits,"maxFloorDeltaM":max_delta,"minSignedFloorM":min_delta,"maxSignedFloorM":max_signed,"supports":supports,"vehicleRouteDistanceM":vehicle,"vehicleLaneIndex":vindex,"pedestrianRouteDistanceM":pedestrian,"pedestrianPathIndex":pindex}
		report.append(row);print("SIGNAL MAST AUDIT ",row)
	var out=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE)
	out.store_string(JSON.stringify({"source":"Actual stage76 existing rendered positions and headless 9 foot probes; minimum distance to currently active same-level vehicle and pedestrian route segments. Diagnostic only; not as-built positions.", "rows":report},"\t"))
	g.queue_free();await process_frame;quit()
