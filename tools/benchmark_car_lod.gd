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
	for ui in [g.hud,g.hint,g.task_hud,g.district]:ui.hide()
	g.cycle.set_hour(14.)
	g.prepare_still(g.car.position)
	var folder=OS.get_environment("FM_VISUAL_QA")
	var p=(g.car.position+g.garage.parked.position)*.5+Vector3.UP*.7
	g.sun.shadow_enabled=false
	for distance in [9,35,78,145]:
		g.camera.position=p+Vector3(.93,.34,.15).normalized()*distance
		g.camera.look_at(p)
		for enabled in [true,false]:
			g.car.visible=enabled
			g.garage.parked.visible=enabled
			for i in 4:await RenderingServer.frame_post_draw
			var vp=root
			print("DRAW ",distance," ",enabled," ",vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)," ",vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
			if enabled:root.get_texture().get_image().save_png(folder+"/"+str(distance)+".png")
	g.queue_free()
	await process_frame
	quit()
