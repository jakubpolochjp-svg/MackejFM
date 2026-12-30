extends SceneTree
func _init():call_deferred("run")
func run():
	var city=load("res://main.tscn").instantiate()
	root.add_child(city)
	city.busy=true
	city.cycle.set_hour(14.)
	await physics_frame
	var index=0
	for target in [Vector3(399.44,-9.04,225.78),Vector3(-296.99,-31.72,339.24),Vector3(306.41,17.46,-540.74),Vector3(732.54,-15.51,772.36),Vector3(1518.5,-13.88,694.8),Vector3(4563.5,12.86,1530.7)]:
		city.prepare_still(target)
		city.camera.position=target+Vector3(10,9,10)
		city.camera.look_at(target)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var path=OS.get_environment("TMPDIR")+"/roof"+str(index)+".jpg"
		var err=root.get_texture().get_image().save_jpg(path,.96)
		assert(err==OK)
		index+=1
	print("PASS finish captures ",index)
	quit()
