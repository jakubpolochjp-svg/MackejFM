extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	g.player.hide()
	for ui in [g.hud,g.hint,g.task_hud,g.district]:ui.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses={
		"polarka":[147,416,61,403,5,12],
		"mcd":[153,461,132,480,4,3],
		"kovarna":[1143,869,1136,894,4,4],
		"adria":[1119,925,1116,944,2.4,2],
		"richtr":[484,737,466,721,6,6],
		"kb":[464,812,488,816,5,7],
		"station":[493,836,473,846,3,5],
		"platform":[422,899,470,862,6,5],
		"ramp":[133.59,591.89,150.12,598.82,3,1]
	}
	for name in poses:
		var a=poses[name]
		var target=Vector3(a[2],0,a[3])
		g.prepare_still(target)
		g.cycle.set_hour(1. if name=="polarka" else 14.)
		g.city_sites.tick(.1,g.cycle.night)
		g.camera.position=g.on_floor(Vector3(a[0],0,a[1]))+Vector3.UP*a[4]
		g.camera.look_at(g.on_floor(target)+Vector3.UP*a[5])
		if name=="ramp":
			g.camera.position.y=-24.22
			g.camera.look_at(Vector3(a[2],-26.43,a[3]))
		for i in 3:await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_jpg(folder+"/"+name+".jpg",.94)==OK)
		print("CAPTURE ",name)
	print("PASS district sites")
	g.queue_free()
	await process_frame
	quit()
