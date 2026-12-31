extends SceneTree
# Actual integrated production candidate, no injected mesh. Toggle only
# castle's shadow caster for same-camera A/B diagnostic.
func _init():call_deferred("run")
func shot(folder,name):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("CASTLE91 RUNTIME ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var id="BU.29274925"
	var eye=Vector3(-102.,33.,72.)
	assert(await g.settle(Vector3(eye.x,0.,eye.z)));await physics_frame
	var poses=[
		["01-south",Vector3(-102.,33.,72.),Vector3(-101.,9.,-3.)],
		["02-east",Vector3(-28.,14.,-16.),Vector3(-107.,8.,-3.)],
		["03-west",Vector3(-182.,22.,-18.),Vector3(-100.,7.,-4.)]]
	for r in poses:
		eye=r[1];g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
		g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(r[2])
		assert(g.resident.has(id) and g.model_visible(id))
		var inst:MeshInstance3D=g.resident[id].get_child(0)
		var caster:MeshInstance3D=g.resident[id].get_node("CastleClosedShadowProxy")
		assert(inst.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		assert(caster.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY and caster.visible)
		assert(caster.mesh.surface_get_array_index_len(0)==8960*3)
		caster.visible=false;inst.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		await shot(folder,r[0]+"-before")
		caster.visible=true;inst.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		await shot(folder,r[0]+"-after")
	print("CASTLE91 RUNTIME AB PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
