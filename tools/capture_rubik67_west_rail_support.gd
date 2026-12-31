extends SceneTree
# Current main scene support of the two proposed upper and two lower
# missing western safety rails. Only actual physics ray results.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik67_west_rail_design.json"))
	var rows=[]
	for r in data.rails:
		var list=[];var focus=Vector3.INF
		for p in r.rows:
			var spot=Vector3(p.xz[0],-23.,p.xz[1])
			if focus.distance_to(spot)>6.:
				g.prioritize(spot);await physics_frame;await physics_frame;focus=spot
			var a=Vector3(spot.x,0.,spot.z);var b=Vector3(spot.x,-50.,spot.z)
			if r.kind=="lower":a.y=-23.7;b.y=-25.
			var query=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()]);query.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(query)
			list.append({"s":p.s,"hit":null if hit.is_empty() else {"y":hit.position.y,"body":String(hit.collider.name),"normalY":hit.normal.y}})
		rows.append({"wall":r.wall,"kind":r.kind,"rows":list})
		print("WEST RAIL SUPPORT ",r.wall," ",r.kind," count ",list.size())
	var out=FileAccess.open("user://rubik67_west_rail_support.json",FileAccess.WRITE);out.store_string(JSON.stringify(rows))
	quit()
