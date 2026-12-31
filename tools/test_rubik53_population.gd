extends SceneTree
# Test actual runtime traffic, with a stationary player on a verified island.
# Separate lower and upper levels and ensure no finite-route wrapping.
func _init():call_deferred("run")
func run():
	var hz=60;var seconds=180
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		if arg.begins_with("--seconds="):seconds=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.rubik_open_enabled=true;g.life.rubik_signal_enabled=false;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.prioritize(Vector3(528,-16.6,299));await physics_frame;await physics_frame
	g.player.position=Vector3(528,-16.5,299)
	g.car.position=Vector3(0,0,0)
	g.life.set_population_enabled(true)
	var prev={};var visits={};var failures=[];var peak=0;var upper=0;var lower=0;var moving_upper=0;var moving_lower=0;var stalls={};var overlap_ticks=0
	for tick in hz*seconds:
		await physics_frame
		g.train.tick(dt);g.local_life(dt)
		var local_count=0;var now=0
		for a in g.life.vehicles:
			if not a.open_route:continue
			local_count+=1
			if prev.has(a.order) and a.at+0.001<prev[a.order]:failures.append("route wrapped "+str(a.order));break
			prev[a.order]=a.at
			var key=str(a.route_index-g.life.rubik_route_begin)
			var pos=a.root.position
			if Vector2(pos.x-538.,pos.z-295.).length()<40.:
				now+=1;visits[key]=true
				if pos.y>-20.:
					upper+=1
					if a.speed>.5:moving_upper+=1
				else:
					lower+=1
					if a.speed>.5:moving_lower+=1
				stalls[a.order]=int(stalls.get(a.order,0))+1 if a.speed<.1 else 0
				if stalls[a.order]>hz*50:failures.append("core stall "+str(key));break
		if tick%5==0:
			for i in g.life.vehicles.size():
				for j in range(i+1,g.life.vehicles.size()):
					var a=g.life.vehicles[i];var b=g.life.vehicles[j]
					if (a.open_route or b.open_route) and g.life.overlaps(a.root.transform,b.root.transform):overlap_ticks+=1
		peak=maxi(peak,local_count)
		if tick%int(hz*20)==0:print("POP ",tick/hz," local ",local_count," core ",now," visit ",visits.keys())
		if not failures.is_empty():break
	print("POPULATION MATRIX ",hz," peak local ",peak," route IDs ",visits.keys()," upper ",upper," lower ",lower," moving upper ",moving_upper," moving lower ",moving_lower," spawns ",g.life.rubik_spawn_visits," overlaps sampled ",overlap_ticks," failures ",failures)
	g.queue_free();await process_frame
	quit(0 if failures.is_empty() and peak>0 and moving_upper>0 and moving_lower>0 and overlap_ticks==0 else 1)
