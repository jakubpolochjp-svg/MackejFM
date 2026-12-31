extends SceneTree
# Original real traffic shader versus same shader without duplicate
# FRONT_FACING reversal. Actual GL framebuffer and actual game fleet meshes.
# Diagnostic only: this script does not change the active game shader.
func _init():call_deferred("run")
func panel(x:float, backwards:bool, mat:ShaderMaterial)->MeshInstance3D:
	var a=[];a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(-.75,-.75,0),Vector3(-.75,.75,0),Vector3(.75,.75,0),Vector3(.75,-.75,0)])
	var n=Vector3.BACK if not backwards else Vector3.FORWARD
	a[Mesh.ARRAY_NORMAL]=PackedVector3Array([n,n,n,n])
	var c=Color(.68,.57,.45,1)
	a[Mesh.ARRAY_COLOR]=PackedColorArray([c,c,c,c])
	a[Mesh.ARRAY_TEX_UV]=PackedVector2Array([Vector2(1.,0.),Vector2(1.,0.),Vector2(1.,0.),Vector2(1.,0.)])
	a[Mesh.ARRAY_INDEX]=PackedInt32Array([0,2,1,0,3,2] if backwards else [0,1,2,0,2,3])
	var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);mesh.surface_set_material(0,mat)
	var m=MeshInstance3D.new();m.mesh=mesh;m.position.x=x
	return m
func sample(img:Image,x:int,y:int)->Vector3:
	var total=Vector3.ZERO
	for yy in range(y-5,y+6):
		for xx in range(x-5,x+6):
			var c=img.get_pixel(xx,yy);total+=Vector3(c.r,c.g,c.b)
	return total/121.
func metrics(img:Image):
	var nonbackground=0;var dark=0
	for y in range(0,img.get_height(),2):
		for x in range(0,img.get_width(),2):
			var c=img.get_pixel(x,y)
			if c.r>.65 and c.b>.65 and c.g<.30:continue
			nonbackground+=1
			if (c.r+c.g+c.b)/3.<.18:dark+=1
	return [nonbackground,dark]
func run():
	assert(DisplayServer.get_name()!="headless","Requires real renderer")
	var active=load("res://traffic.gdshader").code
	var original=active
	var corrected=active.replace("\tif(!FRONT_FACING)n=-n;\n\tNORMAL=n;\n","")
	if original==corrected:
		original=corrected.replace("vec3 n=normalize(NORMAL);","vec3 n=normalize(NORMAL);\n if(!FRONT_FACING)n=-n; NORMAL=n;")
	assert(original!=corrected and corrected.contains("cull_disabled"))
	var old_shader=Shader.new();old_shader.code=original
	var fix_shader=Shader.new();fix_shader.code=corrected
	var old=ShaderMaterial.new();old.shader=old_shader
	var fixed=ShaderMaterial.new();fixed.shader=fix_shader
	for mat in [old,fixed]:
		mat.set_shader_parameter("paint",Color(.79,.79,.79));mat.set_shader_parameter("lamps",0.);mat.set_shader_parameter("brakes",0.)
	var vp=SubViewport.new();vp.size=Vector2i(320,160);vp.own_world_3d=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var scene=Node3D.new();vp.add_child(scene)
	var env=WorldEnvironment.new();env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR;env.environment.background_color=Color(.08,.08,.08)
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.environment.ambient_light_color=Color.WHITE;env.environment.ambient_light_energy=.16
	scene.add_child(env)
	var light=DirectionalLight3D.new();light.light_energy=1.;light.shadow_enabled=false;scene.add_child(light)
	var cam=Camera3D.new();cam.projection=Camera3D.PROJECTION_ORTHOGONAL;cam.size=4.;cam.position=Vector3(0,0,5);scene.add_child(cam);cam.current=true
	var pa=panel(-1.,false,old);var pb=panel(1.,true,old);scene.add_child(pa);scene.add_child(pb)
	for j in 3:await RenderingServer.frame_post_draw
	var im=vp.get_texture().get_image();var old_delta=sample(im,120,80).distance_to(sample(im,200,80))
	pa.material_override=fixed;pb.material_override=fixed
	for j in 3:await RenderingServer.frame_post_draw
	im=vp.get_texture().get_image();var fix_delta=sample(im,120,80).distance_to(sample(im,200,80))
	print("ACTUAL TRAFFIC WINDING original delta ",old_delta," corrected delta ",fix_delta)
	assert(old_delta>.15 and fix_delta<.045)
	pa.queue_free();pb.queue_free();await process_frame
	# Actual packed NPC meshes and actual old/new shader, no proxy vehicle.
	vp.size=Vector2i(800,720)
	env.environment.background_color=Color(.9,0.,.9)
	env.environment.ambient_light_energy=.28
	light.rotation_degrees=Vector3(-48.,-25.,0.)
	cam.size=5.8;cam.position=Vector3(3.2,5.6,4.0);cam.look_at(Vector3(0,.8,0))
	var loader=preload("res://assets.gd").new()
	var folder=OS.get_environment("FM_VISUAL_QA")
	for kind in ["octestate","brok","prach","mlada"]:
		for near in [false,true]:
			var id="fleet_"+kind+("_near" if near else "")
			var node=MeshInstance3D.new();node.mesh=loader.mesh(id);scene.add_child(node)
			var results=[]
			for i in [0,1]:
				node.material_override=old if i==0 else fixed
				for j in 3:await RenderingServer.frame_post_draw
				im=vp.get_texture().get_image();assert(not im.is_empty())
				results.append(metrics(im))
				if near and kind in ["octestate","prach"]:
					assert(im.save_jpg("%s/%s-%s.jpg"%[folder,id,"old" if i==0 else "fixed"],.94)==OK)
			print("ACTUAL FLEET NORMAL ",id," original/nonbg-dark ",results[0]," corrected ",results[1]," triangles ",node.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3)
			node.queue_free();await process_frame
	print("ACTUAL TRAFFIC NORMAL A/B PASS diagnostic only, 8 exact meshes tested")
	vp.queue_free();await process_frame;quit()
