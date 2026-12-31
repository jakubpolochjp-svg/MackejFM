extends SceneTree
# Actual main-scene measured roof review, no fake photos or removed trees;
# any unverified exterior neutral walls remain visibly incomplete.
func _init():call_deferred("run")
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var body:StaticBody3D=g.get_node("Measured_BU_29274926");var center=body.position
	# In this diagnostic only, recover exact old retained fallback for a
	# same-scene visual A/B. It is not part of gameplay or collision.
	var old=MeshInstance3D.new();old.mesh=g.assets.mesh("block_9_10");old.material_override=g.block_material;g.add_child(old);old.visible=false
	var new_mesh:MeshInstance3D=body.get_child(0)
	var roof=Vector3(center.x,0.,center.z)
	var poses=[["01-roof-context",Vector3(center.x,45.,center.z),Vector3(center.x,-7.,center.z),true,75.],["02-west-oblique",roof+Vector3(-35.,17.,-7.),roof+Vector3(0.,-3.,0.),false,0.],["03-southeast-oblique",roof+Vector3(30.,17.,32.),roof+Vector3(0.,-3.,2.),false,0.],["04-north-oblique",roof+Vector3(15.,17.,-37.),roof+Vector3(-2.,-3.,-4.),false,0.]]
	for r in poses:
		g.prepare_still(r[1]);g.prioritize(r[1]);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(r[1],false,false)
		g.player.position=r[1];g.player.hide()
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if r[3] else Camera3D.PROJECTION_PERSPECTIVE
		if r[3]:g.camera.size=r[4]
		else:g.camera.fov=65.
		g.camera.position=r[1];g.camera.look_at(r[2],Vector3(0,0,-1) if r[3] else Vector3.UP)
		var states=["after"]
		if r[0] in ["01-roof-context","02-west-oblique"]:states=["before","after"]
		for state in states:
			old.visible=state=="before";new_mesh.visible=state=="after"
			for j in 4:await RenderingServer.frame_post_draw
			var img=root.get_texture().get_image();assert(not img.is_empty() and img.get_width()>=1000)
			var filename=r[0]+"-"+state+".jpg";assert(img.save_jpg(folder+"/"+filename,.94)==OK)
			print("ACTUAL STEP1265 ",filename," ",img.get_size()," pose ",r[1])
	print("ACTUAL MEASURED STEP1265 RENDER PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
