extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);g.busy=true;await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik48_qa.json"))
	var checked=0;var misses=0;var max_delta=0.
	for key in data.allUpperProfiles:
		var points=data.allUpperProfiles[key]
		for row in points:
			var p=Vector3(row[0],row[1],row[2])
			if p.x<490 or p.x>575 or p.z<252 or p.z>328:continue
			var h=g.bridge_at(p)
			checked+=1
			if h.is_empty() or absf(h.position.y-p.y)>.75:
				misses+=1;print("UPPER MISS ",key," ",p," ",h)
			elif not h.is_empty():max_delta=maxf(max_delta,absf(h.position.y-p.y))
	print("UPPER profiles ",checked," missing ",misses," max error ",max_delta)
	# Exact lower and upper route center at intersection, two distinct support planes.
	var upper=Vector3(537.79,-17.16,295.05)
	var lower=Vector3(535.27,-23.59,292.39)
	var u=g.bridge_at(upper);var l=g.bridge_at(lower)
	assert(not u.is_empty() and not l.is_empty() and u.position.y-l.position.y>5.5)
	print("LEVEL separation ",u.position.y-l.position.y," m")
	g.queue_free();await process_frame
	quit(0 if checked>=100 and misses==0 else 1)
