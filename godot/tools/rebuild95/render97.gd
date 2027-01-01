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
	var poses=[[608.84, 399.586, 628.8, 393.06], [641.053, 365.833, 665.73, 357.645], [667.623, 414.8, 675.51, 439.575], [804.824, 240.792, 807.34, 266.67], [597.295, 575.875, 615.68, 594.26], [665.458, 576.972, 641.43, 586.905], [843.919, 158.709, 849.36, 174.815], [910.856, 235.815, 913.6, 261.67], [976.36, 279.439, 997.2, 276.85], [1062.704, 272.176, 1041.85, 274.65], [1045.571, 274.054, 1066.45, 271.8], [817.98, 941.043, 824.135, 920.965], [902.743, 966.753, 908.88, 946.67], [1320.576, 478.633, 1324.05, 504.4], [1296.997, 1131.171, 1321.9, 1123.7], [1793.845, 703.994, 1796.05, 729.9], [1844.041, 699.69, 1846.2, 725.6], [1960.885, 763.012, 1977.85, 764.1], [2006.798, 1134.212, 2009.6, 1113.4]]
	print("shadow defaults ",g.sun.shadow_bias," ",g.sun.shadow_normal_bias," ",g.sun.directional_shadow_mode)
	for i in poses.size():
		var pose=poses[i]
		g.cycle.set_hour(9.0 if i in [0,1,2,4,8,9] else 15.366)
		var eye=Vector3(pose[0],0,pose[1])
		g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*2.15
		g.camera.look_at(g.on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*6.)
		await shot(folder,str(i)+"street")
		if i in [0,3,7,11,16]:
			g.quality(true)
			await shot(folder,str(i)+"performance")
			g.quality(false)
	print("PASS street shadows")
	g.queue_free()
	await process_frame
	quit()
