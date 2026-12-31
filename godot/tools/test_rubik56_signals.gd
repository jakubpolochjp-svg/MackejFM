extends SceneTree
# Actual NPC dynamics at Rubikova. Stationary player on a verified refuge;
# signal timing in game (not a reproduction of the actual road controller).
func _init():call_deferred("run")
func run():
	var hz=60;var seconds=600
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		if arg.begins_with("--seconds="):seconds=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.prioritize(Vector3(528,-16.5,299));await physics_frame;await physics_frame
	g.player.position=Vector3(528,-16.5,299);g.car.position=Vector3(0,0,0)
	g.life.rubik_open_enabled=true;g.life.rubik_signal_enabled=true;g.life.set_population_enabled(true)
	var overlaps=0;var upper=0;var lower=0;var moving_upper=0;var moving_lower=0;var peak_local=0;var peak_core=0;var seen={};var waits={};var all_waits={};var late_start=[];var fail=[]
	for tick in hz*seconds:
		await physics_frame
		g.train.tick(dt);g.local_life(dt)
		var count=0;var core=0
		if tick==hz*int(seconds*.5):late_start=g.life.rubik_signal_entries.duplicate()
		for a in g.life.vehicles:
			if not a.open_route:continue
			count+=1
			all_waits[a.order]=int(all_waits.get(a.order,0))+1 if a.speed<.1 and not a.finished else 0
			if all_waits[a.order]>hz*180:
				fail.append(["remote approach stall",a.route_index,a.root.position]);break
			var pos=a.root.position
			if Vector2(pos.x-538.,pos.z-295.).length()<40.:
				core+=1
				if pos.y>-20.:
					upper+=1
					if a.speed>.5:moving_upper+=1
				else:
					lower+=1
					if a.speed>.5:moving_lower+=1
				seen[a.route_index-g.life.rubik_route_begin]=true
				waits[a.order]=int(waits.get(a.order,0))+1 if a.speed<.1 else 0
				if waits[a.order]>hz*160:
					fail.append(["long stall",a.route_index,a.root.position]);break
		peak_local=maxi(peak_local,count);peak_core=maxi(peak_core,core)
		if tick%5==0:
			for i in g.life.vehicles.size():
				for j in range(i+1,g.life.vehicles.size()):
					var a=g.life.vehicles[i];var b=g.life.vehicles[j]
					if (a.open_route or b.open_route) and g.life.overlaps(a.root.transform,b.root.transform):overlaps+=1
		if tick%(hz*60)==0:
			print("SIGNALS ",tick/hz," group ",g.life.rubik_signal_group," state ",g.life.rubik_signal_state," entries ",g.life.rubik_signal_entries," waiting ticks ",g.life.rubik_signal_wait_ticks," local ",count," core ",core)
			if tick>=hz*300 and core==0:
				for a in g.life.vehicles:
					if a.open_route:
						var r=g.life.rubik_signal_rows.get(a.route_index,{})
						print("APPROACH DEBUG ",a.order," route ",a.route_index-g.life.rubik_route_begin," at ",a.at," speed ",a.speed," pos ",a.root.position," phase ",r.get("group",-1)," stop ",r.get("stopAt",-1)," crossing limit ",g.life.crossing_limits.get(a,-1.))
		if not fail.is_empty():break
	print("SIGNAL MATRIX ",hz," seconds ",seconds," changes ",g.life.rubik_signal_phase_changes," entries ",g.life.rubik_signal_entries," waits ",g.life.rubik_signal_wait_ticks," clearance ticks ",g.life.rubik_signal_clearance_ticks," violations ",g.life.rubik_signal_violations," peak local ",peak_local," peak core ",peak_core," upper ",upper," lower ",lower," moving upper ",moving_upper," moving lower ",moving_lower," overlaps ",overlaps," route IDs ",seen.keys()," failures ",fail)
	var late=[]
	for i in 4:late.append(g.life.rubik_signal_entries[i]-(late_start[i] if late_start.size()==4 else 0))
	print("LATE LIVENESS ",late," all phases continue ",late.min()>0)
	var ok=late.min()>0 and fail.is_empty() and overlaps==0 and g.life.rubik_signal_violations==0 and g.life.rubik_signal_phase_changes>=8 and g.life.rubik_signal_wait_ticks>0 and moving_upper>0 and moving_lower>0 and g.life.rubik_signal_entries.min()>0
	g.queue_free();await process_frame
	quit(0 if ok else 1)
