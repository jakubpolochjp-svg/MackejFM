extends SceneTree
func _init():call_deferred("run")
func press(g,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;g._unhandled_input(e)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.preferences.configure("")
	press(g,KEY_M);assert(g.district.visible)
	press(g,KEY_F);assert(g.driving and not g.district.visible and g.car.position.distance_to(g.on_floor(g.district.DAISY_START))<.2)
	assert(not g.road_task.active and not g.walk_task.active)
	for i in maxi(12,hz/5):await physics_frame
	g.busy=true;var from=g.car.position;var contacts=0
	for i in int(hz*1.5):
		await physics_frame;g.stream(g.car.position);g.motion(1./hz,1.,0.,false,false)
		for k in g.car.get_slide_collision_count():
			if absf(g.car.get_slide_collision(k).get_normal().y)<.69:contacts+=1
	print("DAISY_START_DIAG ",from," → ",g.car.position," speed ",g.speed," floor ",g.car.is_on_floor()," contacts ",contacts)
	assert(g.car.position.distance_to(from)>3. and g.car.is_on_floor() and contacts==0,"Actual model-area car start blocked")
	assert(await g.settle(g.car.position));var visible=0
	for id in g.assets.imported_pbr:
		if g.model_visible(id):visible+=1
	assert(visible>=9)
	print("PASS real M→F free-play start, actual drive ",g.car.position.distance_to(from),"m, no contacts, near model count ",visible," rate ",hz)
	g.queue_free();await process_frame;quit()
