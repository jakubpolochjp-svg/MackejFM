extends SceneTree
# Requires a real renderer, including Mesa llvmpipe. Creates two identical
# wall panels with opposite winding and corresponding normal vectors.
# Compare actual framebuffer pixels, then inject the historical double flip
# to confirm that the test detects the original failure.
func _init():call_deferred("run")
func panel(x:float, backwards:bool, mat:ShaderMaterial)->MeshInstance3D:
	var a=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(-.75,-.75,0),Vector3(-.75,.75,0),Vector3(.75,.75,0),Vector3(.75,-.75,0)])
	var n=Vector3.BACK if not backwards else Vector3.FORWARD
	a[Mesh.ARRAY_NORMAL]=PackedVector3Array([n,n,n,n])
	var c=Color(.68,.57,.45,1)
	a[Mesh.ARRAY_COLOR]=PackedColorArray([c,c,c,c])
	a[Mesh.ARRAY_TEX_UV]=PackedVector2Array([Vector2(-1,0),Vector2(-1,1),Vector2(-1,1),Vector2(-1,0)])
	a[Mesh.ARRAY_TEX_UV2]=PackedVector2Array([Vector2.ZERO,Vector2.ZERO,Vector2.ZERO,Vector2.ZERO])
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
func run():
	assert(DisplayServer.get_name()!="headless","Requires an actual graphics renderer")
	var vp=SubViewport.new();vp.size=Vector2i(320,160);vp.own_world_3d=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	var scene=Node3D.new();vp.add_child(scene)
	var env=WorldEnvironment.new();env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR;env.environment.background_color=Color(.08,.08,.08)
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;env.environment.ambient_light_color=Color.WHITE;env.environment.ambient_light_energy=.16
	scene.add_child(env)
	var light=DirectionalLight3D.new();light.light_energy=1.;light.shadow_enabled=false
	scene.add_child(light)
	var cam=Camera3D.new();cam.projection=Camera3D.PROJECTION_ORTHOGONAL;cam.size=4.;cam.position=Vector3(0,0,5);scene.add_child(cam);cam.current=true
	var tex=Image.create(4,4,false,Image.FORMAT_RGBA8);tex.fill(Color.BLACK)
	var blank=ImageTexture.create_from_image(tex)
	for item in ["facade","blocks"]:
		var shader=Shader.new();shader.code=load("res://"+item+".gdshader").code
		var mat=ShaderMaterial.new();mat.shader=shader
		if item=="blocks":
			mat.set_shader_parameter("replacements",blank);mat.set_shader_parameter("roof_tiles",blank);mat.set_shader_parameter("plaster_grain",blank);mat.set_shader_parameter("finishes",false)
		var a=panel(-1.,false,mat);var b=panel(1.,true,mat);scene.add_child(a);scene.add_child(b)
		for _n in 3:await RenderingServer.frame_post_draw
		var img=vp.get_texture().get_image();assert(not img.is_empty())
		var ca=sample(img,120,80);var cb=sample(img,200,80)
		var delta=ca.distance_to(cb)
		assert(delta<.045 and ca.length()>.3 and cb.length()>.3,item+" fixed panel mismatch "+str(delta)+" "+str(ca)+" "+str(cb))
		var original=shader.code
		shader.code=original.replace("void fragment()","void fragment()").replace("vec3 n = normalize(NORMAL);","vec3 n = normalize(NORMAL);\n if (!FRONT_FACING) n=-n; NORMAL=n;").replace("vec3 n=normalize(NORMAL);","vec3 n=normalize(NORMAL);\n if (!FRONT_FACING) n=-n; NORMAL=n;")
		assert(shader.code!=original)
		for _n in 3:await RenderingServer.frame_post_draw
		img=vp.get_texture().get_image();var old_delta=sample(img,120,80).distance_to(sample(img,200,80))
		assert(old_delta>.15,item+" historical double inversion did not reproduce "+str(old_delta))
		print("PASS rendered ",item," correct opposite-winding RGB delta=",delta," historical double-flip delta=",old_delta)
		a.queue_free();b.queue_free();await process_frame
	vp.queue_free();await process_frame;quit()
