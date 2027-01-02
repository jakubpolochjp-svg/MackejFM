extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var eye=Vector3(569.,-13.8,269.8);g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
	root.size=Vector2i(1280,720)
	g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(Vector3(550.,-16.7,275.))
	await process_frame
	var rows=[]
	for px in [[315,660],[438,690],[450,645],[430,710],[506,450],[485,450],[487,412],[490,490],[445,475],[520,405],[435,600],[465,540]]:
		var screen=Vector2(px[0],px[1]);var a=g.camera.project_ray_origin(screen);var b=a+g.camera.project_ray_normal(screen)*100.
		var q=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
		var h=g.get_world_3d().direct_space_state.intersect_ray(q)
		if not h.is_empty():rows.append({"pixel":px,"hit":[h.position.x,h.position.y,h.position.z],"ground":g.ground(h.position.x,h.position.z),"collider":str(h.collider.name)})
		else:rows.append({"pixel":px,"missing":true})
	print("PIXELPROBES ",JSON.stringify(rows))
	g.queue_free();await process_frame;quit()
