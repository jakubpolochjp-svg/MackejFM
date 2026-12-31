extends SceneTree
# Fixed real Godot vehicle-height views, inside both sides of the actual
# tunnel and at the mouths. For visual QA; no NPCs obscure material detail.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
	g.sun.shadow_enabled=true
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-west-mouth-night",Vector3(502,-22.1,313),Vector3(545,-22.2,296),22.],
		["02-inside-east-night",Vector3(532,-21.7,299),Vector3(553,-22.1,291),22.],
		["03-inside-west-night",Vector3(546,-21.7,294),Vector3(520,-22.,304),22.],
		["04-inside-east-day",Vector3(532,-21.7,299),Vector3(553,-22.1,291),14.],
		["05-east-mouth-night",Vector3(570,-21.9,284),Vector3(532,-22.1,299),22.]
	]
	for p in poses:
		g.prepare_still(Vector3(538,0,295));g.cycle.set_hour(p[3])
		g.streetlights.update_lights(p[1],g.cycle.night,false)
		g.player.position=Vector3(500,-50,290)
		g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE
		g.camera.position=p[1];g.camera.look_at(p[2],Vector3.UP)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+p[0]+".png")==OK)
		print("CAPTURE ",p[0])
	g.queue_free();await process_frame;quit()
