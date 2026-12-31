extends SceneTree
# Diagnostic geometry from exact actual graphical 1280x720 view 03,
# pixel-selected visually green protrusions. Headless uses same camera
# transform and actual physics; it does not pretend to render pixels.
func _init():call_deferred("run")
func run():
	root.size=Vector2i(1280,720)
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik72_lower_edges.json"))
	var r=data.rows.filter(func(x):return is_equal_approx(float(x.s),-45.7) and int(x.side)==1)[0]
	var n=Vector3(data.normal[0],0,data.normal[1])
	var e=Vector3(r.edgeXZ[0],r.baseY,r.edgeXZ[1])
	g.prioritize(e);await physics_frame;await physics_frame
	var start=e-n*float(r.startDistanceM)
	var q=PhysicsRayQueryParameters3D.create(start+Vector3.UP*.7,start-Vector3.UP*1.1,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	var h=g.get_world_3d().direct_space_state.intersect_ray(q);assert(not h.is_empty())
	var eye=h.position+Vector3.UP*1.65-n*.3
	g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=75.
	g.camera.position=eye;g.camera.look_at(eye+Vector3(.9318169159622531,0.,-.36292869151748697)*14.+n*3.-Vector3.UP*.8)
	await physics_frame
	var rows=[]
	# The coordinates come from the actual stage73 captured lower shoulder view.
	for xy in [[105,366],[148,367],[158,366],[176,365],[637,408],[632,411],[643,409],[613,404],[693,438],[695,447]]:
		var screen=Vector2(xy[0],xy[1]);var from=g.camera.project_ray_origin(screen);var dir=g.camera.project_ray_normal(screen)
		var ray=PhysicsRayQueryParameters3D.create(from,from+dir*150.,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty():rows.append({"pixel":xy,"hit":null})
		else:rows.append({"pixel":xy,"hit":[hit.position.x,hit.position.y,hit.position.z],"collider":String(hit.collider.name),"ground":g.ground(hit.position.x,hit.position.z)})
	var out=FileAccess.open("user://rubik75_green_pixel_probe.json",FileAccess.WRITE);out.store_string(JSON.stringify({"eye":[eye.x,eye.y,eye.z],"rows":rows}))
	print("GREEN PIXEL PROBE ",rows)
	quit()
