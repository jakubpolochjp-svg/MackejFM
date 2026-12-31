extends SceneTree
# Real upper-ramp floor across the measured missing R2 wall edge gap.
func _init():call_deferred("run")
func cast(g,p):
	var excluded=[g.player.get_rid(),g.car.get_rid(),g.get_node("RubikWestEndRails").get_rid(),g.streetlights.get_node("RubikSO401SupportedMasts").get_rid()]
	if g.has_node("RubikWestShoulderSupport"):excluded.append(g.get_node("RubikWestShoulderSupport").get_rid())
	var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,0.,p.y),Vector3(p.x,-50.,p.y),5,excluded);q.hit_back_faces=true
	var h=g.get_world_3d().direct_space_state.intersect_ray(q)
	if h.is_empty():return null
	return {"y":h.position.y,"normalY":h.normal.y,"body":String(h.collider.name)}
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_west_transition_profiles.json"))
	var origin=Vector2(data.originXZ[0],data.originXZ[1]);var axis=Vector2(data.axis[0],data.axis[1]);var n=Vector2(data.normal[0],data.normal[1])
	var rows=[];var focus=Vector3.INF
	for r in data.walls[0].rows:
		if r.stationM<-165.9 or r.stationM>-148.8:continue
		var edge=origin+axis*r.stationM+n*r.normalBoundsM[0]
		var p=Vector3(edge.x,-23.,edge.y)
		if focus.distance_to(p)>5.:
			g.prioritize(p);await physics_frame;await physics_frame;focus=p
		var cap=cast(g,edge+n*.02);var samples=[]
		for j in 25:
			var offset=j*.125
			samples.append({"offset":offset,"hit":cast(g,edge-n*offset)})
		rows.append({"s":r.stationM,"outerN":r.normalBoundsM[0],"edgeXZ":[edge.x,edge.y],"cap":cap,"samples":samples})
	var file=FileAccess.open("user://rubik68_west_shoulder.json",FileAccess.WRITE);file.store_string(JSON.stringify(rows));print("WEST SHOULDER ",rows.size()," 25 samples each")
	quit()
