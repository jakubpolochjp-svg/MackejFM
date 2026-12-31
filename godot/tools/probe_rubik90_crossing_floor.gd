extends SceneTree
# Dense actual top crossing floor around user-reported overlapping strip.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var boxes=[["NW_outer",508,517,275,284],["NE_outer",537,546,268,277],["SW_inner",526,534,301,313],["SW_outer",527,536,314,323]]
	var rows=[]
	for b in boxes:
		var mid=Vector3((b[1]+b[2])*.5,-16.,(b[3]+b[4])*.5)
		g.prepare_still(mid);g.prioritize(mid);await physics_frame;await physics_frame
		for i in range((b[2]-b[1])*8):
			for j in range((b[4]-b[3])*8):
				var x=b[1]+(float(i)+.5)/8.;var z=b[3]+(float(j)+.5)/8.
				var q=PhysicsRayQueryParameters3D.create(Vector3(x,-12,z),Vector3(x,-25,z),5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
				var h=g.get_world_3d().direct_space_state.intersect_ray(q)
				if not h.is_empty():rows.append([b[0],x,z,h.position.y,h.normal.y,str(h.collider.name)])
	var f=FileAccess.open(OS.get_environment("FM_RUBIK_PROBE"),FileAccess.WRITE);f.store_string(JSON.stringify(rows));f.close()
	print("RUBIK90 CROSSING FLOOR ",rows.size())
	g.queue_free();await process_frame;quit()
