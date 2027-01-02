extends SceneTree
# Diagnostic only on exact stage88: balcony/facade shadows, legacy colors,
# and flat contrast control. Never save a change in the game runtime.
func _init():call_deferred("run")
func shot(folder:String,name:String):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("CASTLE SHADOW DIAG ",name," ",img.get_size())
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
	var base_bias=g.sun.shadow_bias
	var base_normal=g.sun.shadow_normal_bias
	var base_reverse=g.sun.shadow_reverse_cull_face
	var original_cast=inst.cast_shadow
	await shot(folder,"01-south-baseline")
	inst.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	await shot(folder,"02-castle-local-cast-off")
	inst.cast_shadow=original_cast
	g.sun.shadow_normal_bias=0.
	await shot(folder,"03-normal-bias-zero")
	g.sun.shadow_bias=.6;g.sun.shadow_normal_bias=base_normal
	await shot(folder,"04-shadow-bias-06")
	g.sun.shadow_bias=base_bias;g.sun.shadow_reverse_cull_face=not base_reverse
	await shot(folder,"05-reverse-cull")
	g.sun.shadow_bias=base_bias;g.sun.shadow_normal_bias=base_normal;g.sun.shadow_reverse_cull_face=base_reverse
	print("CASTLE SHADOW DIAG PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
