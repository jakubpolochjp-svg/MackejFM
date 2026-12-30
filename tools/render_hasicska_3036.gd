extends SceneTree
# Diagnostic capture of actual Godot scene and current working roof tiers.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(15.366)
	g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
	g.sun.shadow_enabled=true
	var folder=OS.get_environment("FM_VISUAL_QA")
	assert(DisplayServer.get_name()!="headless" and not folder.is_empty() and DirAccess.dir_exists_absolute(folder),"Set FM_VISUAL_QA to an existing output directory")
	var poses=[["01-south-terrace",Vector3(58,0,142),Vector3(58,0,117),5.0],["02-southeast",Vector3(77,0,140),Vector3(57,0,117),8.0],["03-north-side",Vector3(61,0,92),Vector3(58,0,117),4.0],["04-roof-tiers",Vector3(78,0,137),Vector3(58,0,117),24.0]]
	for pose in poses:
		var eye=pose[1];g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*pose[3]
		g.camera.look_at(g.on_floor(pose[2])+Vector3.UP*5.)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+pose[0]+".png")==OK)
		print("CAPTURE ",pose[0])
	g.queue_free();await process_frame;quit()
