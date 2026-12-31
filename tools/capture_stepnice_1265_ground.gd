extends SceneTree
# Current game terrain datum only, no reading or publishing interiors.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var input=OS.get_environment("ZONE_INPUT")
	if input.is_empty():input="res://tools/zamecke_stepnice_1265_evidence.json"
	var data=JSON.parse_string(FileAccess.get_file_as_string(input))
	var center=data.centroidGameAbsolute;var cx=float(center[0])-1110.;var cz=float(center[1])-1070.
	var pivot=g.ground(cx,cz);var focus=Vector3(cx,pivot,cz)
	g.prioritize(focus);await physics_frame;await physics_frame
	var rows=[];var min_y=INF;var max_y=-INF
	for q in data.groundSamplePointsGameAbsolute:
		var x=float(q[0])-1110.;var z=float(q[1])-1070.;var y=g.ground(x,z)
		min_y=minf(min_y,y);max_y=maxf(max_y,y);rows.append([q[0],q[1],y])
	print("STEP 1265 DATUM ",focus," ground sample count ",rows.size()," range ",min_y," to ",max_y)
	var f=FileAccess.open(OS.get_environment("ZONE_OUTPUT"),FileAccess.WRITE);f.store_string(JSON.stringify({"centerGameY":pivot,"centerGameXYZ":[cx,pivot,cz],"minGroundY":min_y,"maxGroundY":max_y,"rows":rows},"\t"))
	g.queue_free();await process_frame;quit()
