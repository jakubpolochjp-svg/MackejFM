extends SceneTree
# Same-camera actual three-state renderer. Only local east visuals toggle.
func _init():call_deferred("run")
func shot(folder,name):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("RUBIK90E AB ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var gap=g.get_node("RubikEastTransitionSupport")
	var paint:MeshInstance3D=g.get_node("rubik50_cad_paint")
	var after=paint.mesh;var before=g.assets.mesh("rubik81_cad_paint")
	var skin=g.get_node("RubikEastTransitionSupport/rubik90_east_seam_visual")
	var poses=[
		["01-east-user-view",Vector3(569.,-13.8,269.8),Vector3(550.,-16.7,275.),14.],
		["02-east-user-night",Vector3(569.,-13.8,269.8),Vector3(550.,-16.7,275.),23.5],
		["03-east-upper-opposite",Vector3(550.,-13.9,278.),Vector3(570.,-16.9,271.),14.],
		["04-east-top",Vector3(560.,-3.,275.),Vector3(561.,-17.,274.),14.]]
	for r in poses:
		var eye=r[1];g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(r[3]);g.streetlights.update_lights(eye,g.cycle.night,false)
		g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
		g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(r[2])
		for state in ["90d","paint","paint-skin"]:
			skin.visible=state=="paint-skin"
			paint.mesh=before if state=="90d" else after
			await shot(folder,r[0]+"-"+state)
	gap.visible=true;skin.visible=true;paint.mesh=after
	print("RUBIK90E AB PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
