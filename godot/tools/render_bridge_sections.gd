extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	g.reset()
	g.player.hide()
	g.cycle.set_hour(14.)
	g.sun.shadow_enabled=true
	var folder=OS.get_environment("FM_VISUAL_QA")
	for shot in [
		["ramp",Vector3(144,-24.3,595),Vector3(160,-27,610),14.],
		["under",Vector3(86,-32.,600),Vector3(125,-32.,570),22.],
		["north",Vector3(518,-13.,249),Vector3(538,-16.4,290),14.],
		["tunnel",Vector3(532,-21.7,299),Vector3(553,-22.1,291),22.]
	]:
		g.prepare_still(shot[1])
		g.cycle.set_hour(shot[3])
		g.streetlights.update_lights(shot[1],g.cycle.night,false)
		g.camera.position=shot[1]
		g.camera.look_at(shot[2])
		for i in 4:await RenderingServer.frame_post_draw
		print("SECTION ",shot[0]," ",root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)," ",root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		assert(root.get_texture().get_image().save_png(folder+"/"+shot[0]+".png")==OK)
	g.queue_free()
	await process_frame
	quit()
