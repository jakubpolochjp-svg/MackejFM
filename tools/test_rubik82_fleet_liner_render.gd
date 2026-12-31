extends SceneTree
# Existing source mesh vs identical exterior with inboard intrinsic liner
# clearance. Actual GL framebuffer, not generated vehicle pictures.
func _init():call_deferred("run")
func metrics(im:Image):
	var nonbackground=0;var dark=0;var target_dark=0
	for y in range(im.get_height()):
		for x in range(im.get_width()):
			var c=im.get_pixel(x,y)
			if not (c.r>.65 and c.b>.65 and c.g<.30):
				nonbackground+=1
				if (c.r+c.g+c.b)/3.<.18:dark+=1
			if x>=315 and x<342 and y>=413 and y<446 and (c.r+c.g+c.b)/3.<.18:target_dark+=1
	return [nonbackground,dark,target_dark]
func run():
	assert(DisplayServer.get_name()!="headless")
	var vp=SubViewport.new();vp.size=Vector2i(800,720);vp.own_world_3d=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var scene=Node3D.new();vp.add_child(scene)
	var env=WorldEnvironment.new();env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR;env.environment.background_color=Color(.9,0.,.9)
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.environment.ambient_light_color=Color.WHITE;env.environment.ambient_light_energy=.28
	scene.add_child(env)
	var light=DirectionalLight3D.new();light.light_energy=1.;light.shadow_enabled=false;light.rotation_degrees=Vector3(-48.,-25.,0.);scene.add_child(light)
	var cam=Camera3D.new();cam.projection=Camera3D.PROJECTION_ORTHOGONAL;cam.size=5.8;cam.position=Vector3(3.2,5.6,4.0);scene.add_child(cam);cam.look_at(Vector3(0,.8,0));cam.current=true
	var mat=ShaderMaterial.new();mat.shader=load("res://traffic.gdshader");mat.set_shader_parameter("paint",Color(.79,.79,.79));mat.set_shader_parameter("lamps",0.);mat.set_shader_parameter("brakes",0.)
	assert(not mat.shader.code.contains("if(!FRONT_FACING)"))
	var loader=preload("res://assets.gd").new()
	var folder=OS.get_environment("FM_VISUAL_QA")
	for near in [false,true]:
		var id="fleet_octestate"+("_near" if near else "")
		var node=MeshInstance3D.new();node.material_override=mat;scene.add_child(node)
		var scores=[]
		for patched in [false,true]:
			node.mesh=loader.mesh(("rubik82_" if patched else "")+id)
			for j in 3:await RenderingServer.frame_post_draw
			var im=vp.get_texture().get_image();assert(not im.is_empty());scores.append(metrics(im))
			assert(im.save_jpg("%s/%s-%s.jpg"%[folder,id,"inset" if patched else "original-liner"],.94)==OK)
		print("ACTUAL FLEET LINER A/B ",id," original ",scores[0]," inset ",scores[1]," [silhouette/dark/target dark]")
		# Interior liner inset must not materially shrink outer silhouette.
		assert(absf(scores[0][0]-scores[1][0])<scores[0][0]*.005)
		if near:assert(scores[1][2]<scores[0][2]*.75)
		node.queue_free();await process_frame
	print("ACTUAL FLEET LINER RENDER PASS")
	vp.queue_free();await process_frame;quit()
