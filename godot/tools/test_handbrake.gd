extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	g.visit_daisy_models();await physics_frame;g.car.test_move(g.car.transform,Vector3.DOWN*.45)
	for i in 5:await physics_frame;g.motion(dt,0.,0.,true,false)
	g.speed=20.;var p=g.car.position;var contacts=0
	# Actual straight high-speed driving on a verified 99-m mapped street.
	for i in int(.5*hz):
		await physics_frame;g.stream(g.car.position);g.motion(dt,1.,0.,false,false)
		for k in g.car.get_slide_collision_count():
			if absf(g.car.get_slide_collision(k).get_normal().y)<.69:contacts+=1
	assert(g.car.position.distance_to(p)>7. and contacts==0 and g.car.is_on_floor())
	# Modest lateral lag from real physical movement with the handbrake.
	var peak=0.;var old=g.speed
	for i in int(.45*hz):
		await physics_frame;g.stream(g.car.position);g.motion(dt,0.,.65,true,false);peak=maxf(peak,absf(g.road_slip))
	assert(peak>.025 and peak<=g.HANDBRAKE_SLIP_MAX+.00001 and g.speed<old,"Expected modest slip with actual deceleration")
	for i in int(.4*hz):await physics_frame;g.motion(dt,0.,0.,false,false)
	assert(absf(g.road_slip)<.01,"Slip must recover after release")
	g.speed=8.;g.road_slip=0.;g.steering=0.
	for i in hz:await physics_frame;g.motion(dt,0.,0.,true,false)
	assert(absf(g.speed)<.01 and absf(g.road_slip)<.001,"Straight Space brake remains a stop")
	g.reset();assert(g.road_slip==0.)
	# Isolated actual production drive calculation at identical 20 m/s,
	# demonstrating the new smaller response in the first few frames.
	g.car.position=g.on_floor(g.district.DAISY_START);g.speed=20.;g.car.rotation.y=g.district.DAISY_YAW;g.steering=0.;g.drive(dt,0.,1.,false)
	assert(absf(g.steering)<1.38*dt and absf(g.road_slip)<.001)
	print("PASS high-speed straight drive, handbrake peak ",peak," rad, release, straight stop and reduced steering response; rate ",hz)
	g.queue_free();await process_frame;for i in 12:await process_frame
	quit()
