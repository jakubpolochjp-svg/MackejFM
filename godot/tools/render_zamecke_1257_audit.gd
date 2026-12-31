extends SceneTree
# Diagnostic only: actual existing 1257 model, square-facing street frontage,
# adjacent public context and roof. No runtime, texture or collision edits.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var front=Vector3(5.75,2.17,36.75)
	var normal=Vector3(.153,0.,-.988).normalized()
	var along=Vector3(.988,0.,.153).normalized()
	assert(await g.settle(front+normal*12.));await physics_frame
	assert(g.resident.has("BU.29274919") and g.model_visible("BU.29274919"))
	var body=g.resident["BU.29274919"];var mesh=body.get_child(0).mesh
	assert(int(g.by_id["BU.29274919"][5])==11498)
	print("ACTUAL EXISTING 1257 model position ",body.position," mesh bbox ",mesh.get_aabb()," surfaces ",mesh.get_surface_count()," children ",body.get_child_count())
	if DisplayServer.get_name()=="headless":
		g.queue_free();await process_frame;quit();return
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-front-full",front+normal*21.+Vector3(0.,5.9,0.),front+Vector3(0.,5.9,0.),true,18.],
		["02-parter-straight",front+normal*10.+Vector3(0.,2.2,0.),front+Vector3(0.,2.2,0.),true,11.],
		["03-parter-oblique",front+normal*7.-along*7.+Vector3(0.,1.7,0.),front+Vector3(0.,2.0,0.),false,0.],
		["04-roof-context",Vector3(3.9,40.,51.08),Vector3(3.9,2.17,51.08),true,45.],
		["05-square-context",front+normal*32.+along*7.+Vector3(0.,6.,0.),front+Vector3(0.,5.,0.),false,0.]]
	for r in poses:
		g.prepare_still(r[1]);g.prioritize(r[1]);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(r[1],false,false);g.player.position=r[1];g.player.hide()
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if r[3] else Camera3D.PROJECTION_PERSPECTIVE
		if r[3]:g.camera.size=r[4]
		else:g.camera.fov=65.
		g.camera.position=r[1];g.camera.look_at(r[2],Vector3(0,0,-1) if r[0]=="04-roof-context" else Vector3.UP)
		for j in 4:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.get_width()>=1000)
		var filename=r[0]+".jpg";assert(img.save_jpg(folder+"/"+filename,.94)==OK)
		print("ACTUAL 1257 ",filename," ",img.get_size()," pose ",r[1])
	print("ACTUAL 1257 EXISTING EXTERIOR RENDER PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
