extends SceneTree
# Confirm underlying actual physical terrain throughout the newly
# material-covered, already marked north approach. No new collider.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik80_north_road_mask_qa.json"))
	var failures=[];var checked=0;var max_delta=0.;var heights=[];var max_jump=0.
	for i in range(0,data.bounds.size(),8):
		var row=data.bounds[i];var z=float(row[0]);var xmid=lerpf(row[1],row[2],.5)
		g.prioritize(Vector3(xmid,0.,z));await physics_frame;await physics_frame
		var vals=[]
		for f in [.08,.25,.5,.75,.92]:
			var x=lerpf(row[1],row[2],f);var expected=g.ground(x,z)
			var p=Vector3(x,expected,z);var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.8,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(ray)
			if h.is_empty():failures.append([x,z,"floor miss"]);continue
			var error=absf(h.position.y-expected);max_delta=maxf(max_delta,error)
			if error>.25:failures.append([x,z,"floor delta",error])
			vals.append(h.position.y);checked+=1
		if heights.size()==vals.size():
			for j in vals.size():max_jump=maxf(max_jump,absf(vals[j]-heights[j]))
		heights=vals
	var prior=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik80_north_green_probe.json"))
	var equal=0;var max_prior=0.
	for row in prior.rows:
		if row.hit==null:continue
		var p=Vector3(row.hit[0],row.hit[1],row.hit[2]);g.prioritize(p);await physics_frame;await physics_frame
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.8,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
		var h=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if h.is_empty():failures.append([row.pixel,"prior miss"]);continue
		var d=absf(h.position.y-p.y);max_prior=maxf(max_prior,d)
		if d>.001:failures.append([row.pixel,"prior changed",d])
		else:equal+=1
	print("NORTH ROAD MATERIAL SUPPORT ",checked," physical rays (27 slices x5), max ground delta ",max_delta," max longitudinal jump /1m ",max_jump," prior pixel supports identical ",equal," max prior delta ",max_prior," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if checked==135 and equal==15 and failures.is_empty() else 1)
