extends SceneTree
# Diagnostic only. Existing stage91 exterior at close public viewpoints;
# no new interior or altered source.
func _init():call_deferred("run")
func shot(folder,name):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("CASTLE92 DETAIL ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var id="BU.29274925"
	var eye=Vector3(-39.,6.,-16.)
	assert(await g.settle(Vector3(eye.x,0.,eye.z)));await physics_frame
	var poses=[
		["01-front-gate",Vector3(-40.,6.,-16.),Vector3(-60.,6.,-17.)],
		["02-front-square",Vector3(-19.,6.,-9.),Vector3(-61.,8.,-8.)],
		["03-southwest-arches",Vector3(-123.,8.,26.),Vector3(-124.,8.,10.)],
		["04-park-gloriet",Vector3(-177.,7.,-15.),Vector3(-150.,8.,-5.)],
		["05-southward-path",Vector3(-111.,5.,38.),Vector3(-86.,8.,36.)]]
	for r in poses:
		eye=r[1];g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
		g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(r[2])
		assert(g.resident.has(id) and g.model_visible(id))
		await shot(folder,r[0])
	print("CASTLE92 DETAIL PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
