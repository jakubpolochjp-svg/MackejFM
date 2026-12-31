extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_paint_candidates.json"))
	g.prepare_still(Vector3(560,-17,276));g.prioritize(Vector3(560,-17,276));await physics_frame;await physics_frame
	var rows=[]
	for r in data.vertices:
		var p=Vector3(r.xyz[0],r.xyz[1],r.xyz[2])
		var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.7,p-Vector3.UP*1.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
		var h=g.get_world_3d().direct_space_state.intersect_ray(q)
		if h.is_empty():
			var neighbors=[]
			for dx in [-.01,0.,.01]:
				for dz in [-.01,0.,.01]:
					if dx==0. and dz==0.:continue
					var e=p+Vector3(dx,0,dz);var nq=PhysicsRayQueryParameters3D.create(e+Vector3.UP*.7,e-Vector3.UP*1.,5,[g.player.get_rid(),g.car.get_rid()]);nq.hit_back_faces=true
					var nh=g.get_world_3d().direct_space_state.intersect_ray(nq)
					if not nh.is_empty():neighbors.append([dx,dz,nh.position.y,nh.normal.y,str(nh.collider.name)])
			rows.append({"index":r.index,"xyz":r.xyz,"floorY":null,"neighbors10mm":neighbors})
		else:rows.append({"index":r.index,"xyz":r.xyz,"floorY":h.position.y,"normalY":h.normal.y,"collider":str(h.collider.name)})
	var f=FileAccess.open(OS.get_environment("FM_RUBIK_PROBE"),FileAccess.WRITE);f.store_string(JSON.stringify(rows));f.close()
	print("RUBIK90 EAST PAINT RAYS ",rows.size())
	g.queue_free();await process_frame;quit()
