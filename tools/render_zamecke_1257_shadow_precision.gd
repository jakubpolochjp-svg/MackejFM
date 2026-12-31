extends SceneTree
# Diagnostic only: a fixed camera over actual existing standing-seam roof.
# Evaluate depth precision and bias without changing the shipped project.
func _init():call_deferred("run")
func shot(folder:String,name:String):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("SHADOW_QA ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var bits="16" if ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/16_bits") else "high"
	print("SHADOW_QA depth ",bits," original bias ",g.sun.shadow_bias," normal ",g.sun.shadow_normal_bias," map px ",ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size"))
	var top=Vector3(3.9,40.,51.08)
	assert(await g.settle(Vector3(3.9,0.,51.08)));await physics_frame
	g.prepare_still(top);g.prioritize(top);await physics_frame;await physics_frame
	g.cycle.set_hour(14.);g.streetlights.update_lights(top,false,false)
	g.player.position=top;g.player.hide();g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL;g.camera.size=45.;g.camera.position=top;g.camera.look_at(Vector3(3.9,2.17,51.08),Vector3(0,0,-1))
	var variants=[
		["baseline",.1,2.,false,true],
		["normal0",.1,0.,false,true],
		["bias06",.6,2.,false,true],
		["reverse-cull",.1,2.,true,true]]
	for v in variants:
		g.sun.shadow_bias=v[1];g.sun.shadow_normal_bias=v[2];g.sun.shadow_reverse_cull_face=v[3];g.sun.shadow_enabled=v[4]
		await shot(folder,bits+"-roof-"+v[0])
	g.sun.shadow_enabled=true;g.sun.shadow_bias=.1;g.sun.shadow_normal_bias=2.;g.sun.shadow_reverse_cull_face=false
	var front=Vector3(5.75,2.171113,36.75);var outward=Vector3(.153,0.,-.988).normalized()
	var eye=front+outward*10.
	g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
	g.player.position=g.on_floor(eye);g.player.hide()
	g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=g.on_floor(eye)+Vector3.UP*2.05;g.camera.look_at(front+Vector3.UP*2.4)
	await shot(folder,bits+"-street-baseline")
	print("SHADOW_QA PASS ",bits," ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
