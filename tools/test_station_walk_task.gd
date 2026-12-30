extends SceneTree
func _init():call_deferred("run")
func run():
	var w=preload("res://walk_task.gd").new();assert(w.initialize())
	var access={"source":"436173770","lower":Vector3(4822.919,10.54266,1660.646),"landing":Vector3(4824.058,11.06399,1656.603)}
	assert(not w.begin_station(Vector3.ZERO,access))
	assert(w.begin_station(Vector3(4816.5,10.6,1682.8),access) and w.checkpoints.size()==4 and w.min_walk==20.)
	var start=Vector3(4823.001,10.86409,1695.072);assert(w.begin_station(start,access))
	assert(w.advance(w.points[-1],true,true,1./60.)=="" and not w.active)
	assert(w.begin_station(start,access))
	var route=w.points.duplicate();var id=""
	for i in range(1,route.size()):
		var n=ceili(route[i-1].distance_to(route[i])/.1)
		for k in range(1,n+1):
			var point=route[i-1].lerp(route[i],float(k)/n)
			if i==route.size()-1:point.y=10.4
			id=w.advance(point,true,true,1./30.);assert(id=="")
	assert(w.active and w.index==w.checkpoints.size()-1)
	id=w.advance(route[-1],true,true,1./30.);assert(id==w.STATION_ID and not w.active)
	var tasks=preload("res://transport_tasks.gd").new();var file="user://station-walk-%d.cfg"%Time.get_ticks_usec()
	var cfg=ConfigFile.new();cfg.set_value("transport","version",1);cfg.set_value("transport","completed",["309","310"]);assert(cfg.save(file)==OK)
	cfg.set_value("transport","completed",["car_mistek_dobra"]);assert(cfg.save(file+".drive")==OK)
	cfg.set_value("transport","completed",["walk_mistek_square"]);assert(cfg.save(file+".walk")==OK)
	var old=FileAccess.get_file_as_bytes(file);var old_car=FileAccess.get_file_as_bytes(file+".drive");var old_walk=FileAccess.get_file_as_bytes(file+".walk")
	tasks.configure(file);assert(tasks.points()==550)
	assert(tasks.award_walk(id) and tasks.points()==600 and not tasks.award_walk(id))
	var reload=preload("res://transport_tasks.gd").new();reload.configure(file);assert(reload.points()==600 and reload.station_completed.size()==1)
	assert(FileAccess.get_file_as_bytes(file)==old and FileAccess.get_file_as_bytes(file+".drive")==old_car and FileAccess.get_file_as_bytes(file+".walk")==old_walk)
	for ext in ["",".tmp",".bak",".drive",".drive.tmp",".drive.bak",".walk",".walk.tmp",".walk.bak",".station",".station.tmp",".station.bak"]:
		if FileAccess.file_exists(file+ext):DirAccess.remove_absolute(ProjectSettings.globalize_path(file+ext))
	assert(w.initialize() and w.begin(w.points[0]) and w.task_id==w.ID)
	print("PASS Dobrá pedestrian station task, platform height gate, unique 50 reward, all prior profiles byte-identical, Místek restored")
	quit()
