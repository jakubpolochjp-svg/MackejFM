extends SceneTree
# Diagnostic only. Locate defects from the five newly supplied player screenshots.
func _init():call_deferred("run")
func floor_at(g,x:float,z:float):
	var q=PhysicsRayQueryParameters3D.create(Vector3(x,20,z),Vector3(x,-52,z),5,[g.player.get_rid(),g.car.get_rid()])
	q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-core-plan",Vector2(538.,295.),Vector2(538.,295.),true,105.],
		["02-nw-cross",Vector2(511.,280.),Vector2(524.,292.),false,4.0],
		["03-ne-cross",Vector2(557.,270.),Vector2(544.,285.),false,4.0],
		["04-sw-cross",Vector2(522.,316.),Vector2(531.,304.),false,4.0],
		["05-se-cross",Vector2(557.,310.),Vector2(547.,296.),false,4.0],
		["06-south-bridge-west",Vector2(541.,344.),Vector2(536.,326.),false,2.0],
		["07-south-bridge-east",Vector2(560.,340.),Vector2(555.,319.),false,2.0],
		["08-west-upper-ramp",Vector2(486.,313.),Vector2(517.,296.),false,4.0],
		["09-east-upper-ramp",Vector2(580.,283.),Vector2(553.,295.),false,4.0],
		["10-north-krevni-centre",Vector2(513.,243.),Vector2(513.,260.),false,3.8]
	]
	for r in poses:
		var xz:Vector2=r[1];var aim:Vector2=r[2]
		var point=Vector3(xz.x,-16,xz.y);g.prepare_still(point);g.prioritize(point);await physics_frame;await physics_frame
		var f=floor_at(g,xz.x,xz.y);var t=floor_at(g,aim.x,aim.y);assert(not f.is_empty() and not t.is_empty(),r[0])
		var eye=f.position+Vector3.UP*float(r[4]);var target=t.position+Vector3.UP*.3
		if r[3]:eye=Vector3(xz.x,100.,xz.y);target=Vector3(aim.x,-20.,aim.y)
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide()
		g.player.position=point;g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if r[3] else Camera3D.PROJECTION_PERSPECTIVE
		if r[3]:g.camera.size=float(r[4])
		else:g.camera.fov=75.
		g.camera.position=eye;g.camera.look_at(target,Vector3(0,0,-1) if r[3] else Vector3.UP)
		for j in 4:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+r[0]+".jpg",.94)==OK)
		print("RUBIK90 ACTUAL ",r[0]," floor ",f.position," eye ",eye," target ",target)
	print("RUBIK90 ACTUAL PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
