extends SceneTree
# Uncomposited actual main-scene capture, requires a working graphical display.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	assert(not folder.is_empty())
	var poses=[
		["01-west-day",14.,Vector3(434.,-22.,329.),Vector3(463.,-17.,337.),false,0.],
		["02-east-day",14.,Vector3(635.,-21.4,258.),Vector3(610.,-14.,267.),false,0.],
		["03-west-night",22.,Vector3(434.,-22.,329.),Vector3(463.,-17.,337.),false,0.],
		["04-approach-overview",14.,Vector3(536.,90.,298.),Vector3(536.,-20.,298.),true,180.]
	]
	for r in poses:
		g.prioritize(r[2]);await physics_frame;await physics_frame
		g.player.position=r[2];g.life.set_population_enabled(true)
		g.cycle.set_hour(r[1]);g.streetlights.update_lights(r[2],g.cycle.night,false)
		for i in 180:g.local_life(1./60.)
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if r[4] else Camera3D.PROJECTION_PERSPECTIVE
		if r[4]:g.camera.size=r[5]
		else:g.camera.fov=75.
		g.camera.position=r[2];g.camera.look_at(r[3],Vector3(0,0,-1) if r[4] else Vector3.UP)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+r[0]+".png")==OK)
		print("SO401 actual capture ",r[0]," masts ",g.streetlights.rubik_design_count," heads ",g.streetlights.high_heads.size()," pool ",g.streetlights.selected.size())
		g.life.set_population_enabled(false)
	g.queue_free();await process_frame;quit()
