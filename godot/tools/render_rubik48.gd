extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(14.)
	g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
	g.sun.shadow_enabled=true
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-plan",Vector3(538,75,295),Vector3(538,-16.8,295),true,100.],
		["02-overhead-west",Vector3(470,48,350),Vector3(541,-17.,295),false,0.],
		["03-overhead-east",Vector3(602,40,248),Vector3(541,-17.,295),false,0.],
		["04-portal-west",Vector3(502,-22.1,313),Vector3(545,-22.2,296),false,0.],
		["05-upper-north",Vector3(522,-13.6,258),Vector3(547,-15.0,314),false,0.],
		["06-upper-south",Vector3(566,-14.5,340),Vector3(530,-15.6,281),false,0.]
	]
	for pose in poses:
		g.prepare_still(Vector3(538,0,295))
		g.player.position=Vector3(500,-50,290)
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if pose[3] else Camera3D.PROJECTION_PERSPECTIVE
		if pose[3]:g.camera.size=pose[4]
		g.camera.position=pose[1];g.camera.look_at(pose[2],Vector3.FORWARD if pose[3] else Vector3.UP)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+pose[0]+".png")==OK)
		print("CAPTURE ",pose[0])
	g.queue_free();await process_frame;quit()
