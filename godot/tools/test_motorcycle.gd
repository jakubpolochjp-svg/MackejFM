extends SceneTree
func _init():call_deferred("run")

func tick(g,dt,throttle,steer=0.,brake=false):
	await physics_frame
	g.stream(g.car.position)
	g.motion(dt,throttle,steer,brake,false)

func require(value:bool,message:String):
	if not value:
		printerr("FAIL motorcycle: ",message)
		quit(1)
		assert(value,message)

func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var dt=1./hz
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.visit_daisy_models()
	g.life.set_population_enabled(false) # isolated handling test; traffic has separate regressions
	await physics_frame
	for i in 6:await tick(g,dt,0.,0.,true)
	require(g.driving and g.motorcycle.ready_model,"model loaded/driving")
	# Use the actual B key handler and physics-tick transaction.
	g.busy=false
	var key=InputEventKey.new()
	key.physical_keycode=KEY_B
	key.pressed=true
	g._unhandled_input(key)
	require(g.moto_swap_requested,"B request accepted")
	for i in 3:await physics_frame
	g.busy=true
	require(g.moto_active,"switch at stop through key handler")
	await physics_frame
	require(g.moto_active and g.motorcycle.visible and not g.chassis.visible,"visibility swap")
	for c in g.car_shapes:require(c.disabled,"car collider disabled")
	for c in g.motorcycle.shapes:require(not c.disabled,"motorcycle collider active")
	for i in 10:await tick(g,dt,0.,0.,true)
	require(g.car.is_on_floor(),"resting ground")
	require(g.motorcycle.rider!=null and g.motorcycle.rider.visible,"original seated rider")
	var rider_material=g.motorcycle.rider.material_override
	require(rider_material.albedo_texture!=null and rider_material.albedo_texture.get_width()>64,"source rider texture")
	var meta=JSON.parse_string(FileAccess.get_file_as_string("res://world/legacy_moto_meta.fm"))
	var faces=0
	for part in meta.parts:faces+=int(part.faces)
	require(faces==13300 and meta.parts.size()==7,"source geometry audit")
	var initial=g.car.position
	var zero_yaw=g.car.rotation.y
	var bad_contacts=0
	for i in hz*2:
		await tick(g,dt,1.)
		for k in g.car.get_slide_collision_count():
			if absf(g.car.get_slide_collision(k).get_normal().y)<.69:bad_contacts+=1
	print("accel ",g.speed," distance ",g.car.position.distance_to(initial)," grounded ",g.car.is_on_floor()," contacts ",bad_contacts)
	require(g.speed>10. and g.car.position.distance_to(initial)>10. and g.car.is_on_floor() and bad_contacts==0,"actual acceleration and ground")
	require(not g.swap_motorcycle(),"no moving swap")
	for i in int(.25*hz):await tick(g,dt,.4,.55)
	require(absf(wrapf(g.car.rotation.y-zero_yaw,-PI,PI))>.015 and absf(g.motorcycle.fork.rotation.y)>.01 and absf(g.motorcycle.rotation.z)>.02,"steering and lean")
	require(absf(g.motorcycle.front.rotation.x)>.01,"rolling wheels")
	var velocity=g.speed
	for i in hz*2:await tick(g,dt,0.,0.,true)
	require(absf(g.speed)<.01 and g.car.is_on_floor(),"Space brake stops")
	require(absf(g.motorcycle.rotation.z)<.02,"bank resolves")
	print("braked from ",velocity," at ",g.car.position)
	# Real physics fixture at the current open street: an obstacle
	# beside the bike but inside the wider car shell must prevent swap.
	var blocker=StaticBody3D.new()
	g.add_child(blocker)
	var block_shape=BoxShape3D.new()
	block_shape.size=Vector3(.32,1.,.6)
	g.shape(blocker,block_shape,Vector3.ZERO)
	blocker.global_position=g.car.to_global(Vector3(.76,.86,0.))
	await physics_frame
	require(not g.swap_motorcycle(),"wider vehicle cannot spawn through obstacle")
	blocker.queue_free()
	await physics_frame
	await physics_frame
	# Reverse and stop from actual physics.
	var rev_start=g.car.position
	for i in hz:await tick(g,dt,-1.)
	require(g.speed<-.6 and g.car.position.distance_to(rev_start)>.4,"slow reverse")
	for i in hz:await tick(g,dt,0.,0.,true)
	require(absf(g.speed)<.01,"reverse brake")
	# Place a test-only upright wall on the same road, not a city edit.
	var wall=StaticBody3D.new()
	g.add_child(wall)
	var wall_geom=BoxShape3D.new()
	wall_geom.size=Vector3(5.,3.,.25)
	g.shape(wall,wall_geom,Vector3.ZERO)
	wall.global_transform=g.car.global_transform
	wall.position=g.car.to_global(Vector3(0,1.3,-4.))
	await physics_frame
	var contact=false;var peak=0.
	for i in hz*2:
		await tick(g,dt,1.)
		peak=maxf(peak,g.speed)
		for j in g.car.get_slide_collision_count():
			if g.car.get_slide_collision(j).get_collider()==wall:contact=true
		if contact:break
	require(contact and g.speed<peak*.65 and g.car.to_local(wall.position).z<-.5,"actual wall stops bike")
	wall.queue_free()
	await physics_frame
	for i in hz:await tick(g,dt,0.,0.,true)
	g.interact()
	require(not g.driving and g.player.visible,"E exit")
	await physics_frame
	g.motion(dt,0.,0.,false,false)
	require(not g.motorcycle.rider.visible,"rider disappears when walking")
	require(g.swap_motorcycle(),"return to car")
	await physics_frame
	for c in g.car_shapes:require(not c.disabled,"car collider restored")
	for c in g.motorcycle.shapes:require(c.disabled,"moto collider disabled")
	require(g.chassis.visible and not g.motorcycle.visible,"car visual restored")
	g.reset();await physics_frame
	require(not g.moto_active and g.chassis.visible and g.player.visible,"reset mode")
	print("PASS original motorcycle source, actual ride, steer, lean, brake, exit, collider switch and reset at ",hz," Hz; also blocked swap, reverse and wall impact")
	g.queue_free()
	await process_frame
	for i in 12:await process_frame
	quit()
