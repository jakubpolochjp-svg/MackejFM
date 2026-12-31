extends SceneTree
# Diagnostic only on exact stage88: balcony/facade shadows, legacy colors,
# and flat contrast control. Never save a change in the game runtime.
func _init():call_deferred("run")
func shot(folder:String,name:String):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("CASTLE FACADE DIAG ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var id="BU.29274925"
	var eye=Vector3(-102.,33.,72.)
	assert(await g.settle(Vector3(eye.x,0.,eye.z)));await physics_frame
	g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
	g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide()
	g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.
	g.camera.position=eye;g.camera.look_at(Vector3(-101.,9.,-3.))
	assert(g.resident.has(id) and g.model_visible(id))
	var inst:MeshInstance3D=g.resident[id].get_child(0)
	var src=inst.get_surface_override_material(0)
	await shot(folder,"01-south-baseline")
	g.sun.shadow_enabled=false
	await shot(folder,"02-south-shadow-off")
	var col=StandardMaterial3D.new();col.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;col.vertex_color_use_as_albedo=true;col.vertex_color_is_srgb=true;col.cull_mode=BaseMaterial3D.CULL_DISABLED
	inst.set_surface_override_material(0,col)
	await shot(folder,"03-south-original-vertex-colors-unshaded")
	var flat=StandardMaterial3D.new();flat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;flat.albedo_color=Color("dfded7");flat.cull_mode=BaseMaterial3D.CULL_DISABLED
	inst.set_surface_override_material(0,flat)
	await shot(folder,"04-south-flat-unshaded")
	inst.set_surface_override_material(0,src);g.sun.shadow_enabled=true
	print("CASTLE FACADE DIAG PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
