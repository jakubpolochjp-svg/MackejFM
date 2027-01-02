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
	var entries=JSON.parse_string(FileAccess.get_file_as_string("res://tools/native105.json"))
	for id in entries:
		var row=g.by_id[id]
		var point=Vector3(row[2],0,row[4])
		var size=entries[id][4]
		var distance=clampf(max(size[2]-size[0],size[3]-size[1])*1.15,38.,104.)
		var h=g.assets.mesh(id).get_aabb().size.y
		var target=g.on_floor(point)+Vector3.UP*h*.48
		g.prepare_still(point)
		g.player.position=g.on_floor(point)+Vector3.DOWN*20
		for side in [-1,1]:
			var eye=target+Vector3(distance,.32*h,distance*.37)*side
			eye.y=target.y+h*.31
			g.camera.position=eye
			g.camera.look_at(target)
			await shot(folder,id+str(side))
	print("PASS street models")
	g.queue_free()
	await process_frame
	quit()
