extends SceneTree
# Actual lower carriageway floor and horizontal collision faces.
# Comparison to 2018 design plan section only, not a reconstruction.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik58_wall_sections.json"))
	var rows=[];var missed=0;var floor_missing=0;var exclude=[g.car.get_rid(),g.player.get_rid()]
	for r in data.sections:
		var p=Vector3(r.centerXZ[0],r.expectedLowerY,r.centerXZ[1])
		g.prioritize(p);await physics_frame;await physics_frame
		var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*2.,p-Vector3.UP*2.,5,exclude);q.hit_back_faces=true
		var floor_hit=g.get_world_3d().direct_space_state.intersect_ray(q)
		if floor_hit.is_empty():
			floor_missing+=1;rows.append({"station":r.station,"floorMissing":true});continue
		p.y=floor_hit.position.y
		var n=Vector3(r.normalXZ[0],0.,r.normalXZ[1]);var hits=[]
		for h in [.5,1.4,2.4]:
			var pos=p+Vector3.UP*h;var row=[]
			for side in [-1,1]:
				q=PhysicsRayQueryParameters3D.create(pos,pos+n*side*20.,5,exclude);q.hit_back_faces=true
				var hit=g.get_world_3d().direct_space_state.intersect_ray(q)
				if hit.is_empty():
					row.append(null);missed+=1
				else:
					row.append({"distance":hit.position.distance_to(pos),"position":[hit.position.x,hit.position.y,hit.position.z],"collider":hit.collider.name})
			hits.append({"aboveRoad":h,"sides":row,"width":row[0].distance+row[1].distance if row[0]!=null and row[1]!=null else null})
		rows.append({"station":r.station,"cadPlanGapM":r.cadPlanGapM,"floorY":p.y,"expectedLowerY":r.expectedLowerY,"rays":hits})
	var f=FileAccess.open(OS.get_environment("RUBIK_WALL_SECTION_QA"),FileAccess.WRITE)
	f.store_string(JSON.stringify({"sections":rows,"floorMissing":floor_missing,"horizontalMisses":missed},"\t"))
	print("WALL SECTION STUDY ",rows.size()," floor misses ",floor_missing," horizontal misses ",missed," comparison only")
	g.queue_free();await process_frame;quit()
