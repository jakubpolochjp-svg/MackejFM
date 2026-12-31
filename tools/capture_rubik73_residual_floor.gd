extends SceneTree
# Diagnostic only: original lower shoulder overlap with actual route corridor.
# Measure the real current floor, not extrapolated slope and not collision
# addition. Remaining area must be resolved from actual evidence.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik73_lower_shoulder_residual_queries.json"))
	var focus=Vector3.INF;var total=0;var misses=0;var high=0;var low=0;var max_delta=0.
	for row in data.rows:
		var v=row.vertices;var a=Vector3(v[0][0],v[0][1],v[0][2]);var b=Vector3(v[1][0],v[1][1],v[1][2]);var c=Vector3(v[2][0],v[2][1],v[2][2]);var center=(a+b+c)/3.
		if focus.distance_to(center)>5.:g.prioritize(center);await physics_frame;await physics_frame;focus=center
		row.samples=[]
		for p in [center,(a+b+center)/3.,(b+c+center)/3.,(c+a+center)/3.]:
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.4,p-Vector3.UP*1.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
			if h.is_empty():row.samples.append({"p":[p.x,p.y,p.z],"delta":null});misses+=1
			else:
				var d=h.position.y-p.y;max_delta=maxf(max_delta,absf(d))
				if d>.1:high+=1
				if d<-.1:low+=1
				row.samples.append({"p":[p.x,p.y,p.z],"delta":d,"collider":String(h.collider.name)})
	var out=FileAccess.open("user://rubik73_lower_shoulder_residual_physical.json",FileAccess.WRITE);out.store_string(JSON.stringify(data))
	print("LOWER RESIDUAL ",data.rows.size()," triangles ",total," physical rays ",misses," misses ",high," above ",low," below .1m max abs delta ",max_delta)
	quit()
