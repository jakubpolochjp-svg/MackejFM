extends SceneTree
# Diagnostic contact sheets of the packed assets in dot97.json order.
func _init():call_deferred("run")
func run():
	var folder=OS.get_environment("FM_VISUAL_QA")
	assert(DirAccess.dir_exists_absolute(folder))
	var lib=preload("res://assets.gd").new()
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/dot97.json"))
	var camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=36
	camera.position=Vector3(0,0,50)
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("#dbe4eb")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color.WHITE
	env.ambient_light_energy=.75
	camera.environment=env
	root.add_child(camera)
	var sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-38,32,0)
	root.add_child(sun)
	for page in 9:
		var group=Node3D.new()
		root.add_child(group)
		for j in 15:
			var model=MeshInstance3D.new()
			model.mesh=lib.mesh(data[15*page+j].id)
			model.lod_bias=100.
			group.add_child(model)
		for side in 2:
			for j in 15:
				var model=group.get_child(j)
				var bounds=model.mesh.get_aabb()
				model.rotation_degrees=Vector3(17 if side==0 else -17,30+180*side,0)
				model.scale=Vector3.ONE*11.8/bounds.size.length()
				model.position=Vector3((j%5-2)*12.6,(1-floor(j/5.))*12.,0)-model.basis*bounds.get_center()
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_jpg(folder+"/%d-%d.jpg"%[page,side],.93)==OK)
		group.queue_free()
	print("PASS gallery 135")
	quit()
