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
	var poses=[[2126.0, 473.42, 2120.47, 445.03], [1194.71, 140.32, 1130.05, 172.86], [1130, 224, 1130, 174], [2399.92, 1313.09, 2416.31, 1293.24], [2291.61, 480.82, 2288.5, 461.93], [1944.58, 721.63, 1945.81, 699.19], [2328.29, 679.96, 2331.86, 654.95], [2295.13, 694.26, 2286.75, 674.01], [2267.16, 704.28, 2260.26, 678.54], [1870.04, 1199.42, 1868.47, 1175.45], [1981.03, 857.07, 2004.09, 863.4], [2070.04, 835.2, 2068.23, 857.5], [2034.96, 824.82, 2022.95, 843.36], [1958.26, 813.45, 1982.83, 806.49], [2013.62, 747.83, 2012.14, 770.96], [2049.38, 786.85, 2044.28, 812.12]]
	print("shadow defaults ",g.sun.shadow_bias," ",g.sun.shadow_normal_bias," ",g.sun.directional_shadow_mode)
	for i in poses.size():
		var pose=poses[i]
		g.cycle.set_hour(9.0 if i in [0,1,2,4,8,9] else 15.366)
		var eye=Vector3(pose[0],0,pose[1])
		g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*(3. if i in [1,2] else 5.2)
		g.camera.look_at(g.on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*(3.) )
		await shot(folder,str(i)+"street")
		if i in [1,4]:
			g.quality(true)
			await shot(folder,str(i)+"performance")
			g.quality(false)
	print("PASS street shadows")
	g.queue_free()
	await process_frame
	quit()
