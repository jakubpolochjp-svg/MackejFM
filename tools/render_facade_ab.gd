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
	var candidate=g.assets.plaster.shader.code
	# Inject the historical bug only into an isolated QA scene, for A/B.
	var original=candidate.replace("vec3 n = normalize(NORMAL);","vec3 n = normalize(NORMAL); if (!FRONT_FACING) n=-n; NORMAL=n;")
	assert(candidate!=original)
	var blockfix=g.block_material.shader.code
	var baseblock=blockfix.replace("vec3 n=normalize(NORMAL);","vec3 n=normalize(NORMAL); if (!FRONT_FACING) n=-n; NORMAL=n;")
	assert(blockfix!=baseblock)
	var poses=[["north-row",Vector3(-19,0,-23),Vector3(26,0,-36)],["north-east",Vector3(39,0,-16),Vector3(73,0,-25)],["south-row",Vector3(47,0,34),Vector3(-21,0,49)]]
	for pose in poses:
		g.assets.plaster.shader.code=original
		g.block_material.shader.code=baseblock
		var eye=pose[1];g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*2.15
		g.camera.look_at(g.on_floor(pose[2])+Vector3.UP*3.1)
		g.sun.shadow_enabled=true
		await shot(folder,pose[0]+"-normal-old")
		g.assets.plaster.shader.code=candidate
		g.block_material.shader.code=blockfix
		await shot(folder,pose[0]+"-normal-fixed")
		g.sun.shadow_enabled=false
		await shot(folder,pose[0]+"-normal-fixed-no-shadows")
	g.queue_free();await process_frame;quit()
