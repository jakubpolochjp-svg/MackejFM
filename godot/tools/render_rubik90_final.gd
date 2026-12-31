extends SceneTree
# Real final candidate camera captures. No node/material/physics toggles.
func _init():call_deferred("run")
func shot(folder,name):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("RUBIK90 FINAL ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	assert(g.has_node("RubikLegacyStructures/rubik50_structures"))
	assert(not g.has_node("RubikEastTransitionSupport/rubik90_east_seam_visual"))
	var poses=[
		["01-east-user-view",Vector3(569.,-13.8,269.8),Vector3(550.,-16.7,275.),14.],
		["02-east-opposite",Vector3(550.,-13.9,278.),Vector3(570.,-16.9,271.),14.],
		["03-ne-road-paving",Vector3(544.,-8.,274.),Vector3(541.,-16.5,272.),14.],
		["04-rail-walk",Vector3(549.,-17.5,353.0),Vector3(545.5,-18.7,341.),14.],
		["05-east-night",Vector3(569.,-13.8,269.8),Vector3(550.,-16.7,275.),23.5]]
	for r in poses:
		var eye=r[1];g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(r[3]);g.streetlights.update_lights(eye,g.cycle.night,false)
		g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
		g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(r[2])
		await shot(folder,r[0])
	print("RUBIK90 FINAL PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
