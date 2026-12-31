extends SceneTree
# Confirm actual collision support across candidate blended N/S connector
# and the exact duplicated legacy samples. No production route change.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik55_handoff_candidates.json"))
	var stream=FileAccess.open("res://world/rubik55_traffic.fm",FileAccess.READ)
	var bad=[];var checked=0;var worst=0.
	for row in data.routes:
		var length=stream.get_32()
		var route=stream.get_buffer(length*12).to_vector3_array()
		if row.handoff==null:continue
		var h=row.handoff
		for i in range(length-16,length):
			var p=route[i];g.prioritize(p);await physics_frame;await physics_frame
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.60,p-Vector3.UP*.80,5,[g.player.get_rid(),g.car.get_rid()])
			q.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
			if hit.is_empty():bad.append([row.id,i,"miss"])
			else:
				var err=absf(hit.position.y-(p.y-.024));worst=maxf(worst,err)
				if err>.18:bad.append([row.id,i,err])
			checked+=1
	print("HANDOFF SUPPORT ",checked," max ",worst," failures ",bad)
	g.queue_free();await process_frame
	quit(0 if checked==96 and bad.is_empty() else 1)
