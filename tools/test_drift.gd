extends SceneTree
func _init():call_deferred("run")
func run():
	var d=preload("res://drift.gd").new()
	root.add_child(d)
	assert(d.parked.get_parent()==d,"Uninitialized display must already be owned by drift scene")
	d.persist=false
	d.begin()
	var g=d.gates[0]
	d.advance(g[0],g[0],0.,false,1.)
	assert(not d.started and d.remaining==75.)
	d.slip=.6
	d.advance(g[0]+g[1],g[0]-g[1],10.,false,.15)
	assert(d.passes==0)
	d.begin()
	d.advance(g[0]-g[1],g[0]+g[1],10.,false,.15)
	assert(d.passes==1 and d.score==0)
	d.begin()
	var piers=JSON.parse_string(FileAccess.get_file_as_string("res://world/piers.fm"))[1]
	var clearance=100.
	for i in 10:
		g=d.gates[i]
		var next=d.gates[(i+1)%10][0]
		for row in piers:
			var p=Vector3(row[0],0,row[2])
			clearance=minf(clearance,Geometry3D.get_closest_point_to_segment(p,g[0],next).distance_to(p))
		d.slip=.5
		d.advance(g[0]-g[1],g[0]+g[1],10.,false,.15)
		assert(d.passes==i+1 and d.chain==mini(5,i+1))
	assert(clearance>3.2 and d.score>5000)
	d.advance(g[0],g[0],5.,true,.1)
	assert(d.chain==0 and d.pending==0.)
	d.record_path="user://drift-test-%d.cfg"%Time.get_ticks_usec()
	d.persist=true
	d.advance(g[0],g[0],0.,false,75.)
	var saved=ConfigFile.new()
	assert(saved.load(d.record_path)==OK and saved.get_value("drift","best")==d.score)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(d.record_path))
	assert(d.best==d.score and d.result=="Nový rekord!")
	d.begin()
	d.advance(g[0],g[0]+Vector3.RIGHT*100,10.,false,.1)
	assert(d.result=="Mimo trať" and d.best>0)
	print("PASS drift timing, directions, ten gates, combos, crash, best, bounds. Pier clearance ",clearance)
	quit()
