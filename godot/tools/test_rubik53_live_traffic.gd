extends SceneTree
# Real live-population diagnostic for all 14 Rubikova approaches.
# Actual physical motion, no teleporting during routes. NPC yielding is test-driver only.
func _init():call_deferred("run")
func floor_at(g,xz,lower=false,expected=0.):
	var a=Vector3(xz[0],expected+1. if lower else 5.,xz[1])
	var b=Vector3(xz[0],expected-1. if lower else -60.,xz[1])
	var q=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()])
	q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)

func run():
	var hz=60
	var category="car"
	var only=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		if arg.begins_with("--vehicle="):category=arg.get_slice("=",1)
		if arg.begins_with("--route="):only=arg.get_slice("=",1)
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	g.life.rubik_open_enabled="--rubik-live" in OS.get_cmdline_user_args()
	var respect_signals="--respect-signals" in OS.get_cmdline_user_args()
	g.life.rubik_signal_enabled=respect_signals
	g.life.set_population_enabled(true)
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik51_extended_qa.json"))
	var failures=[];var checked=0;var traveled=0.;var peak_agents=0;var peak_walkers=0;var yield_ticks=0;var npc_contacts=0;var core_peak=0;var core_moving=0;var min_npc=INF;var driver_signal_waits=0;var local_walk_overlap=0
	for r in fixture.routes:
		if only!="" and not r.id.contains(only):continue
		g.life.set_population_enabled(false);g.reset();await physics_frame
		var route=PackedVector3Array()
		var points=r.xz if r.level=="upper" else r.xyz
		var prev=Vector2.INF
		for p in points:
			var xz=p if r.level=="upper" else [p[0],p[2]]
			var loc=Vector2(xz[0],xz[1])
			if prev.distance_to(loc)>10.:
				g.prioritize(Vector3(loc.x,0,loc.y));await physics_frame;await physics_frame;prev=loc
			var hit=floor_at(g,xz,r.level=="lower",0. if r.level=="upper" else p[1])
			if hit.is_empty():
				print("EXT SUPPORT MISS ",category," ",r.id," ",xz," ground ",g.ground(xz[0],xz[1])," expected ",p);break
			if not route.is_empty() and absf(hit.position.y-route[-1].y)>1.0:
				print("EXT SUPPORT JUMP ",category," ",r.id," ",xz," height ",hit.position.y," previous ",route[-1]," collider ",hit.collider.name);break
			route.append(hit.position)
		if route.size()!=points.size():
			failures.append(category+" "+r.id+" support")
			continue
		var driver_signal=null;var driver_stop=-1
		if respect_signals and r.level=="upper":
			for sr in g.life.rubik_signal_rows.values():
				if sr.id==r.id and sr.controlled:driver_signal=sr;break
			if driver_signal!=null:
				var p=Vector3(driver_signal.stopXYZ[0],driver_signal.stopXYZ[1],driver_signal.stopXYZ[2])
				var best=INF
				for i in route.size():
					var d=Vector2(route[i].x-p.x,route[i].z-p.z).length()
					if d<best:best=d;driver_stop=i
		g.reset();g.prioritize(route[0]);await physics_frame;await physics_frame
		var car=g.car
		car.position=route[0]+Vector3.UP*.15
		var forward=route[mini(4,route.size()-1)]-route[0]
		car.rotation.y=atan2(-forward.x,-forward.z);g.player.position=car.position+car.basis.x*2.
		g.interact()
		if not g.driving:failures.append(category+" "+r.id+" entry");continue
		if category=="motorcycle":g.set_motorcycle(true)
		g.life.set_population_enabled(true)
		await physics_frame
		var progress=0;var stuck=0;var contacts=0;var distance=0.;var max_error=0.;var peak=0.;var airborne=0
		var max_steps=int(hz*(r.routeLengthM/1.5+(260. if respect_signals else 100.)))
		for step in max_steps:
			await physics_frame;g.stream(car.position);g.train.tick(dt);g.local_life(dt)
			peak_agents=maxi(peak_agents,g.life.vehicles.size());peak_walkers=maxi(peak_walkers,g.life.walkers.size())
			var here=0
			for agent in g.life.vehicles:
				if Vector2(agent.root.position.x-538.,agent.root.position.z-295.).length()<35.:
					here+=1
					if agent.speed>.5:core_moving+=1
				min_npc=minf(min_npc,agent.root.position.distance_to(car.position))
			core_peak=maxi(core_peak,here)
			var pos=car.position;var best=INF;var prev_i=progress
			for i in range(maxi(0,progress-3),mini(progress+14,route.size())):
				var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
				if gap<best:best=gap;progress=i
			if progress>=route.size()-2:break
			stuck=stuck+1 if prev_i==progress else 0
			if stuck>hz*(180 if respect_signals else 35) or best>3.:
				print("LIVE STUCK ",r.id," pos ",pos," progress ",progress," speed ",g.speed," deviation ",best)
				for a in g.life.vehicles:
					var d=car.to_local(a.root.position)
					if d.length()<25.:print("LIVE NEAR ",a.order," ",d," speed ",a.speed," alignment ",a.forward.dot(-car.basis.z)," world ",a.root.position," route ",a.route_index," at ",a.at)
				break
			var core_distance=Vector2(pos.x-538.,pos.z-295.).length()
			var near=route[mini(progress+(5 if r.level=="upper" else 3),route.size()-1)]-pos
			var later=route[mini(progress+15,route.size()-1)]-pos
			var turn=wrapf(atan2(-near.x,-near.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var speed_target=3.1 if core_distance<72. and r.level=="upper" else lerpf(8.,3.1,smoothstep(.04,.40,bend))
			if absf(turn)>.35:speed_target=minf(speed_target,2.3)
			# Stop behind slower same-lane traffic; for moving cross traffic,
			# yield only where the actual route intersects its footprint.
			var unimpeded=speed_target
			# This is a conservative test driver, not a forced player control.
			# Approach the exact simulated stop bar and wait for own green.
			if driver_signal!=null and driver_stop>=0 and progress<=driver_stop and not g.life.rubik_green(int(driver_signal.group)):
				var to_stop=Vector2(pos.x-route[driver_stop].x,pos.z-route[driver_stop].z).length()
				var ahead_stop=(route[driver_stop]-pos).dot(-car.basis.z)
				if ahead_stop>-.10:
					speed_target=minf(speed_target,maxf(0.,(to_stop-.35)*.85))
					if to_stop<2. and g.speed<.5:driver_signal_waits+=1
			for a in g.life.vehicles:
				var d=car.to_local(a.root.position)
				var along=-d.z
				if along>0. and along<18. and absf(d.x)<1.9 and absf(d.y)<2.1:
					speed_target=minf(speed_target,maxf(0.,(along-5.8)*.8))
				# Use the actual swept future turning path, including initially
				# oncoming NPCs about to turn left. A straight heading-only
				# test missed the route177 turn north of Rubikova.
				if a.route_index==g.life.NORTH_TURN_ROUTE and a.at>g.life.NORTH_TURN_COMMIT and a.at<g.life.NORTH_TURN_CLEAR and d.length()<25. and absf(d.y)<2.1:
					for q in range(progress+2,mini(route.size()-2,progress+35),2):
						var pp=Transform3D(Basis.looking_at((route[q+1]-route[q]).normalized()),route[q]+Vector3.UP*.15)
						if g.life.overlaps(pp,a.root.transform):
							speed_target=minf(speed_target,maxf(0.,(pos.distance_to(route[q])-5.5)*.8));break
				if a.speed>.45 and d.length()<25. and absf(d.y)<2.1:
					for q in range(progress+2,mini(route.size()-2,progress+40),3):
						var travel=pos.distance_to(route[q])
						var our_time=travel/maxf(2.,g.speed)
						var ahead_pose=Transform3D(Basis.looking_at((route[q+1]-route[q]).normalized()),route[q]+Vector3.UP*.15)
						var conflict=false
						for offset in range(0,21,2):
							var their_time=offset/maxf(2.,a.speed)
							if absf(their_time-our_time)>2.0:continue
							if g.life.overlaps(ahead_pose,g.life.route_pose(a,float(offset))):conflict=true;break
						if conflict:
							speed_target=minf(speed_target,maxf(0.,(travel-6.)*.75));break
			for a in g.life.walkers:
				var d=car.to_local(a.root.position)
				if -d.z>0. and -d.z<8. and absf(d.x)<1.4 and absf(d.y)<2.1:
					speed_target=minf(speed_target,maxf(0.,(-d.z-3.)*.8))
			if speed_target<unimpeded:yield_ticks+=1
			var steer_command=-turn*2.7
			if category=="car":
				steer_command=-atan(2.*2.686*sin(turn)/maxf(1.,Vector2(near.x,near.z).length()))/.53
			g.motion(dt,clampf((speed_target-g.speed)*.9,-1.,1.),clampf(steer_command,-1.,1.),false,false)
			for a in g.life.walkers:
				if a.walk_local and g.life.car_person_overlap(car.transform,a.root.position):
					local_walk_overlap+=1
					if local_walk_overlap<4:print("PLAYER WALK OVERLAP ",r.id," ",car.position," ",a.root.position)
			distance+=Vector2(car.position.x-pos.x,car.position.z-pos.z).length()
			max_error=maxf(max_error,absf(pos.y-route[progress].y));peak=maxf(peak,best)
			if not car.is_on_floor():airborne+=1
			for i in car.get_slide_collision_count():
				var col0=car.get_slide_collision(i)
				if col0.get_collider() is AnimatableBody3D and col0.get_collider().collision_layer==2:npc_contacts+=1
				if absf(col0.get_normal().y)<.69:
					contacts+=1
					if contacts<=2:
						var col=car.get_slide_collision(i);print("EXT CONTACT ",col.get_collider().name," ",col.get_position()," ",col.get_normal()," shape ",col.get_collider_shape_index())
		var ok=progress>=route.size()-2 and contacts==0 and max_error<1. and peak<1.8
		print("EXT ",category," ",r.id," ",progress,"/",route.size()," m ",distance," lateral ",peak," height ",max_error," side ",contacts," airborne ",airborne," PASS ",ok," end ",car.position)
		if not ok:failures.append(category+" "+r.id)
		else:checked+=1;traveled+=distance
	print("LIVE MATRIX ",category," passed ",checked," m ",traveled," failed ",failures," peak NPC ",peak_agents," walkers ",peak_walkers," yield ",yield_ticks," contacts ",npc_contacts," core peak ",core_peak," core moving samples ",core_moving," minimum NPC m ",min_npc," driver red waits ",driver_signal_waits," signal violations ",g.life.rubik_signal_violations," pedestrian overlap ",local_walk_overlap," north turn yields ",g.life.north_turn_yields)
	var pass_all=failures.is_empty() and peak_agents>0 and npc_contacts==0 and local_walk_overlap==0 and (not respect_signals or g.life.rubik_signal_violations==0)
	g.queue_free();await process_frame
	quit(0 if pass_all else 1)
