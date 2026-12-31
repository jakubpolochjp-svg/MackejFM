extends SceneTree
# Actual main-scene north at-grade repair, same driver/plan poses as stage80.
# Additional views from physically supported pavement. No compositing.
func _init():call_deferred("run")
func floor_at(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*2.,p-Vector3.UP*2.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var p=Vector3(510.5,-14.85,240.)
	g.prepare_still(p);g.prioritize(p);await physics_frame;await physics_frame
	var f=floor_at(g,p);assert(not f.is_empty())
	var street_eye=f.position+Vector3.UP*1.65
	var p2=Vector3(520.,-15.,246.)
	g.prioritize(p2);await physics_frame;await physics_frame
	var f2=floor_at(g,p2);assert(not f2.is_empty())
	var cross_eye=f2.position+Vector3.UP*1.65
	var p3=Vector3(519.,-15.45,254.)
	g.prioritize(p3);await physics_frame;await physics_frame
	var f3=floor_at(g,p3);assert(not f3.is_empty())
	var opposite_eye=f3.position+Vector3.UP*1.65
	var plan_eye=Vector3(538.,105.,295.)
	var poses=[["01-plan",plan_eye,Vector3(538.,-20.,295.),true],["02-north-driver",street_eye,Vector3(524.,-16.5,271.),false],["03-cross-former-ribbon",cross_eye,Vector3(511.,-14.9,244.),false],["04-north-opposite",opposite_eye,Vector3(509.,-14.5,235.),false]]
	for r in poses:
		g.prepare_still(r[1]);g.prioritize(r[1]);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(r[1],false,false)
		g.player.position=r[1];g.player.hide()
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if r[3] else Camera3D.PROJECTION_PERSPECTIVE
		if r[3]:g.camera.size=180.
		else:g.camera.fov=75.
		g.camera.position=r[1];g.camera.look_at(r[2],Vector3(0,0,-1) if r[3] else Vector3.UP)
		for j in 4:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.get_width()>=1000)
		var name=r[0]+".jpg"
		assert(img.save_jpg(folder+"/"+name,.94)==OK)
		print("ACTUAL NORTH GROUND ",name," eye ",r[1]," size ",img.get_size())
	print("ACTUAL NORTH GROUND GRAPHIC PASS ",RenderingServer.get_video_adapter_name()," / ",RenderingServer.get_current_rendering_method()," north same eye floor ",f.position," cross ",f2.position," opposite ",f3.position)
	g.queue_free();await process_frame;quit()
