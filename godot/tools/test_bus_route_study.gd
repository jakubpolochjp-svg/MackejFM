extends SceneTree
# Every archived derived route study stays within the frozen map; no held
# route is offered as a playable MHD service or current timetable.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);game.busy=true;await physics_frame
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://tools/bus_routes_study.json"))
	var bytes=FileAccess.get_file_as_bytes("res://tools/bus_routes_study.fm")
	assert(game.south.digest(bytes)==d.routeSHA256 and d.coverage.size()==6)
	var f=FileAccess.open("res://tools/bus_routes_study.fm",FileAccess.READ)
	var checked=0;var total=0.;var held=0;var stops=0
	for line in d.lines:
		assert(str(line.status).begins_with("HOLD_"),"unqualified route marked active")
		held+=1
		if not line.has("samples"):continue
		var n=f.get_32();var coords=f.get_buffer(n*8).to_float32_array();assert(n==int(line.samples))
		var first=Vector3(coords[0],0,coords[1]);var prev=first
		var distance=0.
		for i in n:
			var p=Vector3(coords[i*2],0,coords[i*2+1]);assert(game.playable(p),"outside frozen union "+str(p));assert(is_finite(game.surface_height(p)))
			distance+=p.distance_to(prev);prev=p;checked+=1
		assert(prev.distance_to(first)<2.)
		distance+=prev.distance_to(first);total+=distance
		assert(absf(distance-line.lengthM)<.1)
		var old=-1
		for stop in line.stops:
			assert(stop.at>old and stop.at<n and stop.separation<=11.)
			old=stop.at;stops+=1
		assert(line.tightSamplesBelow5m>0 and line.minRadiusM<5.)
	assert(f.get_position()==f.get_length() and held==3)
	print("PASS archived 6 lines coverage; ",checked," route samples, ",total,"m, ",stops," ordered stop events, ",held," held candidates, no active bus route")
	game.queue_free();await process_frame;quit()
