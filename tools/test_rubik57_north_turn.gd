extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var l=g.life;var far=Vector3(7000,0,5000)
	var idx=l.NORTH_TURN_ROUTE;var route=l.lanes[idx]
	l.spawn_car(route,296,idx);var a=l.vehicles[0]
	var north=l.lanes[l.rubik_route_begin+7]
	var p=north[306];var direction=(north[308]-north[304]).normalized()
	var pose=Transform3D(Basis.looking_at(direction),p)
	for t in hz*30:
		await physics_frame;l.move_car(a,dt,far,pose.origin,far,pose,4.)
	var held=absf(a.at-l.NORTH_TURN_STOP)<.15 and a.speed<.12
	var at=a.at;var overlaps=0
	for t in hz*30:
		await physics_frame;l.move_car(a,dt,far,far,far)
		if a.at>l.NORTH_TURN_CLEAR+2.:break
	var cleared=a.at>l.NORTH_TURN_CLEAR+2.
	print("NORTH TURN ",hz," held ",held," at ",at," cleared ",cleared," exit ",a.at," yield ticks ",l.north_turn_yields)
	var ok=held and cleared and l.north_turn_yields>0
	g.queue_free();await process_frame;quit(0 if ok else 1)
