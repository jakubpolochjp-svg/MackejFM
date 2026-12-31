extends SceneTree
# Fixed camera visualization of only new south sidewalk and crossing visual
# corrections; no actual game physics changes during captures.
func _init():call_deferred("run")
func shot(folder,name):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("RUBIK90 AB ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var walk=g.get_node("RubikSouthWalkContinuation");var edge=g.get_node("RubikSouthWalkOuterEdge")
	var surf:MeshInstance3D=g.get_node("rubik52_surface");var after=surf.mesh;var before=g.assets.mesh("rubik52_surface")
	var poses=[
		["01-rail-side",Vector3(541.5,-21.0,350.0),Vector3(546.,-17.8,334.)],
		["02-rail-walk",Vector3(549.,-17.5,353.0),Vector3(545.5,-18.7,341.)],
		["03-nw-outer-cross",Vector3(512.,-8.,285.),Vector3(513.,-16.5,279.)],
		["04-ne-outer-cross",Vector3(544.,-8.,274.),Vector3(541.,-16.5,272.)],
		["05-sw-outer-cross",Vector3(532.,-9.,323.),Vector3(531.,-17.5,318.)],
		["06-sw-inner-cross",Vector3(535.,-9.,310.),Vector3(529.,-17.4,307.)]
	]
	for r in poses:
		var eye=r[1];g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide();g.hud.hide();g.hint.hide()
		g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(r[2])
		for state in ["before","after"]:
			walk.visible=state=="after";edge.visible=state=="after";surf.mesh=after if state=="after" else before
			await shot(folder,r[0]+"-"+state)
	walk.visible=true;edge.visible=true;surf.mesh=after
	print("RUBIK90 AB PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
