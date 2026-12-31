extends SceneTree
# Same-scene A/B from actual game, original existing geometry and the
# documented door only. No raw photos, imagined interior, or compositing.
func _init():call_deferred("run")
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var front=Vector3(5.75,2.171113,36.75)
	var normal=Vector3(.153,0.,-.988).normalized()
	var along=Vector3(-.988,0.,-.153).normalized()
	assert(await g.settle(front+normal*12.));await physics_frame
	var body=g.resident["BU.29274919"];var node:MeshInstance3D=body.get_node("Documented1257CenterDoor")
	var facade:MeshInstance3D=body.get_child(0);var corrected=facade.mesh;var original=g.assets.upload(g.assets.decode("BU.29274919"))
	var folder=OS.get_environment("FM_VISUAL_QA")
	var views=[
		["01-front-player",front+normal*8.,front+Vector3.UP*2.4],
		["02-east-player",front+normal*7.-along*7.,front+Vector3.UP*2.0],
		["03-square-context",front+normal*18.+along*5.,front+Vector3.UP*4.4]]
	for v in views:
		var eye=Vector3(v[1].x,0.,v[1].z)
		g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.position=g.on_floor(eye);g.player.hide()
		g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.
		g.camera.position=g.on_floor(eye)+Vector3.UP*2.05;g.camera.look_at(v[2],Vector3.UP)
		for state in ["before","after"]:
			node.visible=state=="after";facade.mesh=corrected if state=="after" else original
			for j in 4:await RenderingServer.frame_post_draw
			var img=root.get_texture().get_image();assert(not img.is_empty())
			var filename=v[0]+"-"+state+".jpg";assert(img.save_jpg(folder+"/"+filename,.94)==OK)
			print("ACTUAL 1257 DOOR ",filename," ",img.get_size()," pose ",g.camera.position)
	print("ACTUAL 1257 DOOR RENDER PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
