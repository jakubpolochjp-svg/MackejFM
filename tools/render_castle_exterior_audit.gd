extends SceneTree
# Diagnostic only: actual original castle exterior, no changes to simulation/runtime.
func _init(): call_deferred("run")
func shot(folder:String,name:String):
	for j in 4: await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("CASTLE ACTUAL ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var id="BU.29274925"
	var views=[
		["01-castle-square",Vector3(-29.,10.,-5.),Vector3(-105.,12.,-1.),false,0.],
		["02-east-front-oblique",Vector3(-47.,34.,-48.),Vector3(-101.,9.,-3.),false,0.],
		["03-south-exterior",Vector3(-102.,33.,72.),Vector3(-101.,9.,-3.),false,0.],
		["04-roof-coverage",Vector3(-101.,155.,-3.),Vector3(-101.,0.,-3.),true,130.]
	]
	for v in views:
		var eye=v[1];assert(await g.settle(Vector3(eye.x,0.,eye.z)));await physics_frame
		g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide()
		g.player.position=eye
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if v[3] else Camera3D.PROJECTION_PERSPECTIVE
		if v[3]:g.camera.size=v[4]
		else:g.camera.fov=65.
		g.camera.position=eye;g.camera.look_at(v[2],Vector3(0,0,-1) if v[3] else Vector3.UP)
		assert(g.resident.has(id) and g.model_visible(id))
		var inst:MeshInstance3D=g.resident[id].get_child(0)
		var total=0
		for i in inst.mesh.get_surface_count():
			total+=inst.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size()/3
		print("CASTLE ACTUAL ",v[0]," ",id," rendered triangles ",total)
		await shot(folder,v[0])
	print("CASTLE ACTUAL PASS exterior ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
