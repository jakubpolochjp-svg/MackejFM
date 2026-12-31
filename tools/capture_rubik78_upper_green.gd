extends SceneTree
# Diagnostic targeted to stage77 actual northMain screenshot's interior
# green fleck and adjacent paving pixels; not a rendered headless image.
func _init():call_deferred("run")
func run():
	root.size=Vector2i(1280,720)
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var stand=g.get_node("RubikSignals/northMain")
	var p=stand.position;var front=-stand.global_basis.z
	g.prioritize(p);await physics_frame;await physics_frame
	var sample=p+front*4.1
	var q=PhysicsRayQueryParameters3D.create(sample+Vector3.UP*.8,sample-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	var h=g.get_world_3d().direct_space_state.intersect_ray(q);assert(not h.is_empty())
	var eye=h.position+Vector3.UP*1.65;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(p+Vector3.UP*1.775)
	await physics_frame
	var rows=[]
	for xy in [[750,499],[775,499],[780,498],[785,499],[790,500],[800,500],[815,503],[825,504],[840,507],[775,495],[775,510],[600,554],[700,548],[710,520]]:
		var screen=Vector2(xy[0],xy[1]);var f=g.camera.project_ray_origin(screen);var dir=g.camera.project_ray_normal(screen)
		var ray=PhysicsRayQueryParameters3D.create(f,f+dir*150.,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty():rows.append({"pixel":xy,"hit":null})
		else:rows.append({"pixel":xy,"hit":[hit.position.x,hit.position.y,hit.position.z],"collider":String(hit.collider.name),"ground":g.ground(hit.position.x,hit.position.z)})
	var out=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE);out.store_string(JSON.stringify({"eye":[eye.x,eye.y,eye.z],"rows":rows},"\t"))
	print("UPPER GREEN PIXEL PROBE ",eye," ",rows)
	g.queue_free();await process_frame;quit()
