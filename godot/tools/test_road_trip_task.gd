extends SceneTree
func _init():call_deferred("run")
func complete(t,which):
	var route=t.routes[which]
	assert(t.begin(which,route[0]))
	var result=""
	for i in range(1,route.size()):
		# Two half-metre steps per source metre, about 15m/s with a 30Hz step.
		assert(t.advance(route[i-1].lerp(route[i],.5),true,15.,1./30.)=="")
		result=t.advance(route[i],true,0. if i==route.size()-1 else 15.,1./30.)
		if not result.is_empty():break
	assert(result==t.IDS[which],result)
	return result
func run():
	var t=preload("res://road_trip_task.gd").new();assert(t.initialize())
	var p=t.routes[0][0]
	assert(t.begin(0,p))
	assert(t.advance(t.routes[0][900],true,12.,1./30.)=="" and not t.active)
	assert(t.begin(0,p))
	assert(t.advance(p,false,0.,1./30.)=="" and not t.active)
	var tasks=preload("res://transport_tasks.gd").new()
	var path="user://road_trip_test_%d.cfg"%Time.get_ticks_usec()
	tasks.configure(path)
	var id=complete(t,0);assert(tasks.award_drive(id) and tasks.points()==250)
	assert(not tasks.award_drive(id) and tasks.points()==250)
	id=complete(t,1);assert(tasks.award_drive(id) and tasks.points()==600)
	var reload=preload("res://transport_tasks.gd").new();reload.configure(path);assert(reload.points()==600)
	# The original release keeps its own profile, with no unfamiliar IDs.
	assert(reload.completed.is_empty() and reload.drive_completed.size()==2)
	for ext in ["",".tmp",".bak",".drive",".drive.tmp",".drive.bak"]:
		if FileAccess.file_exists(path+ext):DirAccess.remove_absolute(ProjectSettings.globalize_path(path+ext))
	# An already released bus/rail profile stays byte-identical.
	var legacy="user://road_trip_legacy_%d.cfg"%Time.get_ticks_usec()
	var cfg=ConfigFile.new();cfg.set_value("transport","version",1);cfg.set_value("transport","completed",["309","310"]);assert(cfg.save(legacy)==OK)
	var before=FileAccess.get_file_as_bytes(legacy)
	tasks.configure(legacy);assert(tasks.points()==200)
	assert(tasks.award_drive("car_mistek_dobra") and tasks.points()==450)
	assert(FileAccess.get_file_as_bytes(legacy)==before)
	reload.configure(legacy);assert(reload.points()==450 and reload.completed.size()==2 and reload.drive_completed.size()==1)
	for ext in ["",".tmp",".bak",".drive",".drive.tmp",".drive.bak"]:
		if FileAccess.file_exists(legacy+ext):DirAccess.remove_absolute(ProjectSettings.globalize_path(legacy+ext))
	print("PASS road trip source hash, sequential checkpoints, discontinuity, stop/exit, unique rewards and local profile")
	quit()
