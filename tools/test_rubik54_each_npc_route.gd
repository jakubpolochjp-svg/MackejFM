extends SceneTree
# Drive each actual finite NPC lane from start to finish using the runtime
# controller. It must traverse its own core level, never wrap, and stop at
# the far end. Supports are independently checked in the world scene.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.life.rubik_signal_enabled=false;g.life.rubik_handoffs.clear() # Test finite route alone, before city handoff.
	var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik54_traffic_manifest.json"))
	var failures=[];var checked=0;var traveled=0.
	var far=Vector3(7000,0,5000)
	g.life.focus=Vector3(538,-18,295)
	for idx in range(g.life.rubik_route_begin,g.life.rubik_route_end):
		var route=g.life.lanes[idx]
		g.life.spawn_car(route,5,idx)
		var a=g.life.vehicles[0];var prev=a.at;var moved=0.;var core=0;var wrong_level=0;var wraps=0
		for i in int((route.size()/2.+60.)*hz):
			await physics_frame
			var before=a.root.position
			g.life.move_car(a,dt,far,far,far)
			if a.at<prev-.001:wraps+=1;break
			prev=a.at;moved+=a.root.position.distance_to(before)
			var pos=a.root.position
			if Vector2(pos.x-538.,pos.z-295.).length()<30. and a.speed>.5:
				core+=1
				var lower=manifest.routes[idx-g.life.rubik_route_begin].level=="lower"
				if (pos.y<-20.)!=lower:wrong_level+=1
			if a.finished:break
		var ok=a.finished and core>0 and wrong_level==0 and wraps==0
		print("NPC ROUTE ",manifest.routes[idx-g.life.rubik_route_begin].id," moved ",moved," core ",core," wrong level ",wrong_level," wraps ",wraps," finished ",a.finished," PASS ",ok)
		if ok:checked+=1;traveled+=moved
		else:failures.append(idx-g.life.rubik_route_begin)
		g.life.set_population_enabled(true);g.life.set_population_enabled(false)
	print("FINITE NPC MATRIX ",hz," passed ",checked," distance ",traveled," failed ",failures)
	g.queue_free();await process_frame
	quit(0 if checked==14 and failures.is_empty() else 1)
