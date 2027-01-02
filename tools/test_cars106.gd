extends SceneTree
func _init():call_deferred("run")
func shot(g,folder,name):
	if folder.is_empty():return
	for i in 3:await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_jpg(folder+"/"+name+".jpg",.94)==OK)
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	g.reset()
	var folder=OS.get_environment("FM_VISUAL_QA")
	g.cycle.set_hour(14.)
	g.hud.hide();g.hint.hide()
	g.camera.position=g.car.position+Vector3(8,3.8,7)
	g.camera.look_at(g.car.position+Vector3(0,.65,2.25))
	await shot(g,folder,"square")
	var start=g.car.position
	var second=g.garage.parked.position
	assert(not g.garage.electric and start.distance_to(second)>4)
	g.drive(.1,1.,0.,false)
	var petrol=g.speed
	g.reset()
	g.player.position=second+Vector3(0,0,1.8)
	g.interact()
	assert(g.driving and g.garage.electric and g.car.position==second and g.garage.parked.position==start)
	g.drive(.1,1.,0.,false)
	assert(g.speed>petrol*1.25)
	g.drive(1.,0.,1.,false)
	assert(is_equal_approx(absf(g.steering),.53*1.15))
	g.speed=-2.
	await physics_frame
	g.motion(1./60.,-1.,0.,false,false)
	assert(g.garage.reverse.visible)
	g.camera.position=g.car.position+Vector3(6,1.9,1)
	g.camera.look_at(g.car.position+Vector3(0,.7,0))
	await shot(g,folder,"reverse")
	g.speed=0.
	g.motion(1./60.,0.,0.,false,false)
	assert(not g.garage.reverse.visible)
	g.interact()
	assert(not g.driving)
	g.player.position=start+Vector3(0,0,-1.7)
	g.interact()
	assert(g.driving and not g.garage.electric)
	# Exercise a discontinuity much larger than the suspension travel.
	g.car.position.y+=9
	g.suspension(1.,0.,0.)
	for wheel in g.wheels:assert(absf(wheel.position.y-.317)<.241)
	assert(absf(g.chassis.position.y)<.241 and absf(g.chassis.rotation.z)<.35)
	g.reset()
	print("PASS two cars, traction, lock, reverse and bounded suspension")
	g.queue_free()
	await process_frame
	quit()
