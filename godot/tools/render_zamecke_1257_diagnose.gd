extends SceneTree
# Diagnostic only on the exact controlled stage85 runtime. No changes to
# materials, shadows, geometry, textures or collisions persist in gameplay.
func _init():call_deferred("run")
func shot(folder:String,name:String):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("DIAG ",name," ",img.get_size())
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var front=Vector3(5.75,2.17,36.75)
	var normal=Vector3(.153,0.,-.988).normalized()
	var along=Vector3(.988,0.,.153).normalized()
	assert(await g.settle(front+normal*12.));await physics_frame
	var body=g.resident["BU.29274919"]
	var inst:MeshInstance3D=body.get_child(0)
	var folder=OS.get_environment("FM_VISUAL_QA")
	print("DIAG ORIGINAL SHADOW bias ",g.sun.shadow_bias," normal ",g.sun.shadow_normal_bias," splits ",g.sun.directional_shadow_split_1," ",g.sun.directional_shadow_split_2," ",g.sun.directional_shadow_split_3)
	if DisplayServer.get_name()=="headless":g.queue_free();await process_frame;quit();return
	var eye=front+normal*7.-along*7.+Vector3(0.,2.15,0.)
	g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
	g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.position=eye;g.player.hide()
	g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(front+Vector3(0.,2.3,0.))
	await shot(folder,"01-front-base")
	g.sun.shadow_enabled=false
	await shot(folder,"02-front-no-shadow")
	var src=inst.get_surface_override_material(0)
	var col=StandardMaterial3D.new();col.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;col.vertex_color_use_as_albedo=true;col.vertex_color_is_srgb=true;col.cull_mode=BaseMaterial3D.CULL_DISABLED
	inst.set_surface_override_material(0,col)
	await shot(folder,"03-front-original-vertex-colors-unshaded")
	var flat=StandardMaterial3D.new();flat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;flat.albedo_color=Color("dfded7");flat.cull_mode=BaseMaterial3D.CULL_DISABLED
	inst.set_surface_override_material(0,flat)
	await shot(folder,"04-front-flat-unshaded")
	inst.set_surface_override_material(0,src)
	g.sun.shadow_enabled=true;g.sun.shadow_bias=.18;g.sun.shadow_normal_bias=2.0
	await shot(folder,"05-front-bias-variant")
	var top=Vector3(3.9,40.,51.08)
	g.prepare_still(top);g.prioritize(top);await physics_frame;await physics_frame
	g.player.position=top;g.player.hide();g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL;g.camera.size=45.;g.camera.position=top;g.camera.look_at(Vector3(3.9,2.17,51.08),Vector3(0,0,-1))
	await shot(folder,"06-roof-bias")
	g.sun.shadow_enabled=false
	await shot(folder,"07-roof-no-shadow")
	g.queue_free();await process_frame;quit()
