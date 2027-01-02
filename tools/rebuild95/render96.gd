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
	var poses=[[591.1462, 412.8373, 574.395, 419.425], [625.6981, 501.9317, 609.11, 508.92], [757, 252, 760, 270], [527.7427, 553.9136, 541.265, 536.56], [493.6281, 549.9537, 508.85, 534.07], [790.472, 169.958, 772.685, 182.905], [779.9961, 156.0473, 762.635, 169.56], [768.3774, 177.5115, 785.98, 164.315], [811.0977, 164.541, 818.165, 185.375], [826.7186, 184.9968, 819.645, 164.165], [918.8838, 153.5241, 898.3, 161.29], [918, 133, 931, 148]]
	print("shadow defaults ",g.sun.shadow_bias," ",g.sun.shadow_normal_bias," ",g.sun.directional_shadow_mode)
	for i in poses.size():
		var pose=poses[i]
		g.cycle.set_hour(9.0 if i in [0,1,2,4,8,9] else 15.366)
		var eye=Vector3(pose[0],0,pose[1])
		g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*2.15
		g.camera.look_at(g.on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*4.6)
		await shot(folder,str(i)+"street")
		if true:
			g.quality(true)
			await shot(folder,str(i)+"performance")
			g.quality(false)
	print("PASS street shadows")
	g.queue_free()
	await process_frame
	quit()
