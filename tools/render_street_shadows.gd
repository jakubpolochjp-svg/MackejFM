extends SceneTree
# Visual regression in the real game scene; actual fixed street cameras,
# original detail, source AO, shadows retained. No user desktop capture.
func _init():call_deferred("run")
func shot(folder,name):
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_png(folder+"/"+name+".png")==OK)
	print("CAPTURE ",name)
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(15.366)
	g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	assert(DisplayServer.get_name()!="headless" and not folder.is_empty() and DirAccess.dir_exists_absolute(folder),"Set FM_VISUAL_QA to an existing output directory and use a graphics renderer")
	var poses=[[-19,-23,26,-36],[47,34,-21,49],[-456,1153,-488,1159],[-455,1150,-419,1145],[6,22,6,36],[42,-14,73,-25],[-455,1150,-459,1102]]
	print("shadow defaults ",g.sun.shadow_bias," ",g.sun.shadow_normal_bias," ",g.sun.directional_shadow_mode)
	for i in poses.size():
		var pose=poses[i]
		var eye=Vector3(pose[0],0,pose[1])
		g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*2.15
		g.camera.look_at(g.on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*5.)
		await shot(folder,str(i)+"street")
		if i in [0,3,5]:
			g.quality(true)
			await shot(folder,str(i)+"performance")
			g.quality(false)
	print("PASS street shadows")
	g.queue_free()
	await process_frame
	quit()
