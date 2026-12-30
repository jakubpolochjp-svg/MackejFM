extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(14.)
	g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
	g.sun.shadow_enabled=true
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-plan",Vector3(542.929,75,299.227),Vector3(542.929,-16.8,299.227),true,91.918],
		["02-overhead-west",Vector3(470,48,350),Vector3(541,-17.,295),false,0.],
		["03-overhead-east",Vector3(602,40,248),Vector3(541,-17.,295),false,0.],
		["04-portal-west",Vector3(502,-22.1,313),Vector3(545,-22.2,296),false,0.],
		["05-upper-north",Vector3(522,-13.6,258),Vector3(547,-15.0,314),false,0.],
		["06-upper-south",Vector3(556,-16.3,343),Vector3(540,-16.7,298),false,0.],
		["07-north-approach",Vector3(518,-13.,249),Vector3(538,-16.4,290),false,0.],
		["08-south-approach-overhead",Vector3(549,23,328),Vector3(545,-17.5,314),false,0.],
		["09-opposite-portal",Vector3(570,-22.1,282),Vector3(535,-22.2,294),false,0.],
		["10-island-walkway",Vector3(529.8,-15.0,300.6),Vector3(516,-16.7,304),false,0.]
	]
	for pose in poses:
		g.prepare_still(Vector3(538,0,295))
		g.player.position=Vector3(500,-50,290)
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if pose[3] else Camera3D.PROJECTION_PERSPECTIVE
		if pose[3]:g.camera.size=pose[4]
		g.camera.position=pose[1];g.camera.look_at(pose[2],Vector3(-.241019,0.,-.970520) if pose[3] else Vector3.UP)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+pose[0]+".png")==OK)
		print("CAPTURE ",pose[0])
	g.queue_free();await process_frame;quit()
