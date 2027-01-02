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
	g.quality(true)
	g.sun.shadow_enabled=false
	var folder=OS.get_environment("FM_VISUAL_QA")
	var views={
		"frydek":[3,13,16,58,1.8],
		"zamecka":[52,12,-58,5,2.1],
		"mistek":[-451,1147,-490,1167,1.85],
		"svobody":[-465,1150,-433,1105,2.1],
		"nadrazi":[493,836,473,846,2.2],
		"podloubi":[-505.9,1126.9,-456,1113,1.7],
		"trzni":[-500.18,1135.26,-512.58,1117.22,1.75],
		"estakada":[133.59,591.89,150.12,598.82,3.]
	}
	for key in views:
		var v=views[key]
		var point=Vector3(v[0],0,v[1])
		g.prepare_still(point)
		g.camera.position=g.on_floor(point)+Vector3.UP*v[4]
		if key=="estakada":g.camera.position.y=-24.22
		g.camera.look_at(Vector3(v[2],g.camera.position.y+(1.8 if key!="estakada" else -2.),v[3]))
		for i in 5:await RenderingServer.frame_post_draw
		print("SCENE ",key," ",root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)," ",root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		assert(root.get_texture().get_image().save_png(folder+"/"+key+".png")==OK)
	g.queue_free()
	await process_frame
	quit()
