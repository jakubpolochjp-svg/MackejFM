extends SceneTree
# Main-scene local population, on-demand phase, clearance, and actual poses.
func _init():call_deferred("run")
func run():
	var hz=60;var seconds=1200
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		if arg.begins_with("--seconds="):seconds=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var l=g.life
	g.prioritize(Vector3(528,-16.5,299));await physics_frame;await physics_frame
	g.player.position=Vector3(528,-16.5,299);g.car.position=Vector3(0,0,0)
	l.set_population_enabled(true)
	var fail=[];var peak=0;var moving=0;var ped_overlap=0;var person_overlap=0;var vehicle_overlap=0;var upper=0;var lower=0;var phase4=0;var late_start=[];var late_walk=0;var all_walk={}
	for tick in hz*seconds:
		await physics_frame
		g.train.tick(dt);g.local_life(dt)
		var count=0
		if tick==hz*int(seconds*.5):
			late_start=l.rubik_signal_entries.duplicate()
			for k in l.rubik_walk_exits:late_walk+=int(l.rubik_walk_exits[k])
		if l.rubik_signal_group==l.RUBIK_WALK_GROUP:
			phase4+=1
			for i in 4:
				if l.rubik_green(i):fail.append("conflicting green")
			var s=l.rubik_signal_visual
			for i in 4:
				if s.lens_materials[i*3].emission_energy_multiplier<=0.:fail.append("visual red mismatch")
		for a in l.walkers:
			if not a.walk_local:continue
			count+=1;all_walk[a.route_index]=true
			if a.walk_crossing!="":
				if l.rubik_signal_group!=l.RUBIK_WALK_GROUP:fail.append(["crossing during vehicle green",a.walk_crossing])
				moving+=1
			for b in l.walkers:
				if b.walk_local and b.order>a.order and b.root.position.distance_to(a.root.position)<.54:person_overlap+=1
			for b in l.vehicles:
				if l.car_person_overlap(b.root.transform,a.root.position):
					ped_overlap+=1
					if ped_overlap<4:print("PED OVERLAP ",tick," ",a.root.position," ",b.root.position)
		for a in l.vehicles:
			var p=a.root.position
			if not a.open_route or Vector2(p.x-538,p.z-295).length()>40. or a.speed<.5:continue
			if p.y>-20.:upper+=1
			else:lower+=1
		if tick%5==0:
			for i in l.vehicles.size():
				for j in range(i+1,l.vehicles.size()):
					var a=l.vehicles[i];var b=l.vehicles[j]
					if (a.open_route or b.open_route) and l.overlaps(a.root.transform,b.root.transform):vehicle_overlap+=1
		peak=maxi(peak,count)
		if tick%(hz*60)==0:
			print("LIVE WALK ",tick/hz," local ",count," group ",l.rubik_signal_group," state ",l.rubik_signal_state," entries ",l.rubik_signal_entries," walk exits ",l.rubik_walk_exits)
			for a in l.walkers:
				if a.walk_local:print("  PED ",a.route_index," at ",a.at," dir ",a.direction," committed ",a.walk_crossing," waiting ",a.walk_waiting," position ",a.root.position)
		if not fail.is_empty():break
	var late=[];var walk_total=0
	for i in 4:late.append(l.rubik_signal_entries[i]-(late_start[i] if late_start.size()==4 else 0))
	for k in l.rubik_walk_exits:walk_total+=int(l.rubik_walk_exits[k])
	print("LIVE WALK MATRIX ",hz," seconds ",seconds," local routes ",all_walk.size()," peak ",peak," phase ticks ",phase4," ped phases ",l.rubik_walk_phase_count," ped waits ",l.rubik_walk_wait_ticks," pedestrian entries ",l.rubik_walk_entries," exits ",l.rubik_walk_exits," crossing samples ",moving," late exits ",walk_total-late_walk," vehicle entries ",l.rubik_signal_entries," late ",late," upper moving ",upper," lower moving ",lower," car overlaps ",vehicle_overlap," ped overlaps ",ped_overlap," person overlaps ",person_overlap," violations ",l.rubik_signal_violations,"/",l.rubik_walk_violations," failures ",fail.slice(0,10))
	var ok=peak>=3 and all_walk.size()>=3 and l.rubik_walk_exits.size()>=8 and l.rubik_walk_phase_count>=5 and walk_total>late_walk and late.min()>0 and upper>0 and lower>0 and vehicle_overlap==0 and ped_overlap==0 and person_overlap==0 and l.rubik_signal_violations==0 and l.rubik_walk_violations==0 and fail.is_empty()
	g.queue_free();await process_frame;quit(0 if ok else 1)
