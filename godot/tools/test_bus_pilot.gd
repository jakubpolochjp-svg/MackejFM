extends SceneTree
# Source-based passenger pilot, actual body/mesh and static scene collision.
func _init():call_deferred("run")
func run():
	var hz=60;var line_key="309"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		elif arg.begins_with("--line="):line_key=arg.get_slice("=",1)
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz;var dt=1./hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);game.busy=true;await physics_frame
	var bus=load("res://bus_pilot.gd").new();game.add_child(bus);assert(bus.initialize(game) and bus.activate(game,line_key))
	assert(bus.riding and bus.body.collision_layer==2 and bus.can_leave())
	var last=bus.body.position;var moved=0.;var blocked=0;var frames=0;var denied=false
	for i in 200*hz:
		game.stream(bus.body.position);bus.tick(game,dt);await physics_frame
		var delta=last.distance_to(bus.body.position);assert(delta<.40);moved+=delta;last=bus.body.position;frames+=1
		if bus.blocked:blocked+=1
		if bus.distance>30. and not bus.arrived:assert(not bus.can_leave());denied=true
		if bus.arrived:break
	for i in roundi(.8*hz):bus.tick(game,dt);await physics_frame
	assert(bus.arrived and bus.can_leave() and denied and blocked==0 and moved>490.,str([bus.distance,blocked,bus.last_obstacle]))
	var release=bus.release_point(game);assert(release!=null,"no clear curb exit")
	game.player.position=release;game.player.velocity=Vector3.ZERO
	for i in 20:game.motion(dt,0.,0.,false,false);await physics_frame
	assert(game.player.is_on_floor())
	print("PASS BUS PILOT ",hz," Hz ",line_key," ",bus.current_from," -> ",bus.current_to," ",moved,"m, frames ",frames," blocked ",blocked," safe curb ",release)
	game.queue_free();await process_frame;quit()
