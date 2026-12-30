extends SceneTree
# Confirm the two islands are walkable elevated platforms with actual physical
# edge barriers, not a flattened road decal.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik49_qa.json"))
	assert(g.get_node("RubikLegacyPlate").has_node("rubik49_islands") and g.has_node("rubik49_tactile"))
	var walked=0.;var checks=0
	for key in data.islandWalks:
		var rows=data.islandWalks[key];var route=PackedVector3Array()
		for j in range(1,rows.size()-2):
			var a=Vector3(rows[j][0],rows[j][1],rows[j][2]);var b=Vector3(rows[j+1][0],rows[j+1][1],rows[j+1][2])
			var steps=maxi(1,ceili(a.distance_to(b)/.35))
			for i in steps:
				var p=a.lerp(b,float(i)/steps);var hit=g.bridge_at(p)
				assert(not hit.is_empty() and absf(hit.position.y-p.y)<.06,"island support "+str(p))
				route.append(Vector3(p.x,hit.position.y,p.z));checks+=1
		var last=rows[rows.size()-2];route.append(Vector3(last[0],last[1],last[2]))
		g.reset();g.prioritize(route[0]);await physics_frame
		g.driving=false;g.player.position=route[0]+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
		g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
		var progress=0;var contact=0;var travel=0.
		for step in hz*12:
			await physics_frame
			var pos=g.player.position;var best=INF
			for i in range(maxi(0,progress-1),mini(progress+8,route.size())):
				var dd=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
				if dd<best:best=dd;progress=i
			if progress>=route.size()-2:break
			var vec=route[mini(progress+3,route.size()-1)]-pos;g.heading=atan2(-vec.x,-vec.z)
			g.motion(dt,1.,0.,false,false);travel+=Vector2(g.player.position.x-pos.x,g.player.position.z-pos.z).length()
			for i in g.player.get_slide_collision_count():
				if absf(g.player.get_slide_collision(i).get_normal().y)<.69:contact+=1
		print("ISLAND ",key," ",progress,"/",route.size()," ",travel," side ",contact)
		assert(progress>=route.size()-2 and contact==0 and g.player.is_on_floor())
		walked+=travel
	for row in data.railProbes:
		var a=Vector3(row.from[0],row.from[1]+.11,row.from[2]);var b=Vector3(row.to[0],row.to[1]+.11,row.to[2])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1,[g.player.get_rid(),g.car.get_rid()]))
		assert(not hit.is_empty() and hit.collider.name=="RubikLegacyStructures","actual edge guardrail collision "+str(hit))
		checks+=1
	print("PASS two raised island walks ",walked,"m; ",checks," floor and edge barrier rays at ",hz," Hz")
	g.queue_free();await process_frame;quit()
