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
	var poses=[[2, 13, 3, -8], [-451, 1147, -474, 1141], [-518, 1077, -508, 1060], [570, 359, 553, 371], [757, 252, 760, 270], [-507.1499938964844, 604.760009765625, -492.3399963378906, 596.1400146484375], [-493.6300048828125, 446.3900146484375, -493.1000061035156, 427.3900146484375], [-527.8400268554688, 285.3999938964844, -541.8900146484375, 272.6199951171875], [-408.8900146484375, 25.049999237060547, -399.9599914550781, 8.279999732971191], [-280.510009765625, -163.83999633789062, -265.8500061035156, -175.92999267578125], [-90.4000015258789, -243.08999633789062, -71.45999908447266, -243.52999877929688], [244.9499969482422, -62.90999984741211, 256.5799865722656, -47.880001068115234], [577.0599975585938, 399.2699890136719, 583.989990234375, 416.9599914550781], [1083.3900146484375, 928.8800048828125, 1101.9599609375, 932.8599853515625], [3452.830078125, 1216.97998046875, 3471.830078125, 1216.8199462890625]]
	print("shadow defaults ",g.sun.shadow_bias," ",g.sun.shadow_normal_bias," ",g.sun.directional_shadow_mode)
	for i in poses.size():
		var pose=poses[i]
		g.cycle.set_hour(9.0 if i in [0,1,2,4,8,9] else 15.366)
		var eye=Vector3(pose[0],0,pose[1])
		g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*1.72
		g.camera.look_at(g.on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*.3)
		await shot(folder,str(i)+"street")
		if i in [0,1,7,11]:
			g.quality(true)
			await shot(folder,str(i)+"performance")
			g.quality(false)
	print("PASS street shadows")
	g.queue_free()
	await process_frame
	quit()
