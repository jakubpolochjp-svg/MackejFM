extends SceneTree
func _init():call_deferred("run")
func run():
	var w=preload("res://walk_task.gd").new();assert(w.initialize())
	assert(w.begin(w.points[0]))
	assert(w.advance(w.points[2],true,true,1./60.)=="" and not w.active)
	assert(w.begin(w.points[0]))
	assert(w.advance(w.points[0],false,true,1./60.)=="" and not w.active)
	assert(w.begin(w.points[0]))
	# No checkpoint for midair contact with its radius.
	var q=w.points[0];var to=w.checkpoints[0]
	for step in range(1,151):
		var p=q.lerp(to,float(step)/150.);assert(w.advance(p,true,false,1./60.)=="")
	assert(w.index==0);w.advance(to,true,true,1./60.);assert(w.index==1)
	var tasks=preload("res://transport_tasks.gd").new();var file="user://walk-probe-%d.cfg"%Time.get_ticks_usec()
	var cfg=ConfigFile.new();cfg.set_value("transport","version",1);cfg.set_value("transport","completed",["309","310"]);assert(cfg.save(file)==OK)
	cfg.set_value("transport","completed",["car_mistek_dobra"]);assert(cfg.save(file+".drive")==OK)
	var old=FileAccess.get_file_as_bytes(file);var old_car=FileAccess.get_file_as_bytes(file+".drive")
	tasks.configure(file);assert(tasks.points()==450)
	assert(w.begin(w.points[0]));var result=""
	for i in range(1,w.points.size()):
		var n=ceili(w.points[i-1].distance_to(w.points[i])/.1)
		for j in range(1,n+1):
			result=w.advance(w.points[i-1].lerp(w.points[i],float(j)/n),true,true,1./30.)
			if not result.is_empty():break
		if not result.is_empty():break
	assert(result==w.ID, "actual waypoint sequence did not complete")
	assert(tasks.award_walk(result) and tasks.points()==550)
	assert(not tasks.award_walk(result) and tasks.points()==550)
	var fresh=preload("res://transport_tasks.gd").new();fresh.configure(file);assert(fresh.points()==550 and fresh.walk_completed.size()==1)
	assert(FileAccess.get_file_as_bytes(file)==old and FileAccess.get_file_as_bytes(file+".drive")==old_car)
	for ext in ["",".tmp",".bak",".drive",".drive.tmp",".drive.bak",".walk",".walk.tmp",".walk.bak"]:
		if FileAccess.file_exists(file+ext):DirAccess.remove_absolute(ProjectSettings.globalize_path(file+ext))
	print("PASS walking checkpoints, grounded gate, canceled teleport, unique 100 reward, separate compatible profile")
	quit()
