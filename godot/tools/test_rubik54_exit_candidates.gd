extends SceneTree
# Full tunnel alignments (all four lanes) and all ten upper movements from
# source ramp endpoints, through centre, to exits. Actual driving physics only.
func _init():call_deferred("run")
func floor_at(g,xz,lower=false,expected=0.):
	# Keep precise lower-level selection in the actual tunnel; east/west
	# outskirts after the separated ramp merge are on the single roadway.
	var tunnel=lower and xz[0]>=310. and xz[0]<=716.
	var a=Vector3(xz[0],expected+1. if tunnel else 5.,xz[1])
	var b=Vector3(xz[0],expected-1. if tunnel else -60.,xz[1])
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
	g.life.set_population_enabled(false)
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik54_exit_candidates.json"))
	var failures=[];var checked=0;var traveled=0.
	for r in fixture.routes:
		if only!="" and not r.id.contains(only):continue
		g.reset();await physics_frame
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
		g.reset();g.prioritize(route[0]);await physics_frame;await physics_frame
		var car=g.car
		car.position=route[0]+Vector3.UP*.15
		var forward=route[mini(4,route.size()-1)]-route[0]
		car.rotation.y=atan2(-forward.x,-forward.z);g.player.position=car.position+car.basis.x*2.
		g.interact()
		if not g.driving:failures.append(category+" "+r.id+" entry");continue
		if category=="motorcycle":g.set_motorcycle(true)
		await physics_frame
		var progress=0;var stuck=0;var contacts=0;var distance=0.;var max_error=0.;var peak=0.;var airborne=0
		var max_steps=int(hz*(r.routeLengthM/2.1+25.))
		for step in max_steps:
			await physics_frame;g.stream(car.position)
			var pos=car.position;var best=INF;var prev_i=progress
			for i in range(maxi(0,progress-3),mini(progress+14,route.size())):
				var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
				if gap<best:best=gap;progress=i
			if progress>=route.size()-2:break
			stuck=stuck+1 if prev_i==progress else 0
			if stuck>hz*6 or best>3.:break
			var core_distance=Vector2(pos.x-538.,pos.z-295.).length()
			var near=route[mini(progress+(5 if r.level=="upper" else 3),route.size()-1)]-pos
			var later=route[mini(progress+15,route.size()-1)]-pos
			var turn=wrapf(atan2(-near.x,-near.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var speed_target=3.1 if core_distance<72. and r.level=="upper" else lerpf(8.,3.1,smoothstep(.04,.40,bend))
			if absf(turn)>.35:speed_target=minf(speed_target,2.3)
			var steer_command=-turn*2.7
			if category=="car":
				steer_command=-atan(2.*2.686*sin(turn)/maxf(1.,Vector2(near.x,near.z).length()))/.53
			g.motion(dt,clampf((speed_target-g.speed)*.9,-1.,1.),clampf(steer_command,-1.,1.),false,false)
			distance+=Vector2(car.position.x-pos.x,car.position.z-pos.z).length()
			max_error=maxf(max_error,absf(pos.y-route[progress].y));peak=maxf(peak,best)
			if not car.is_on_floor():airborne+=1
			for i in car.get_slide_collision_count():
				if absf(car.get_slide_collision(i).get_normal().y)<.69:
					contacts+=1
					if contacts<=2:
						var col=car.get_slide_collision(i);print("EXT CONTACT ",col.get_collider().name," ",col.get_position()," ",col.get_normal()," shape ",col.get_collider_shape_index())
		var ok=progress>=route.size()-2 and contacts==0 and max_error<1. and peak<1.8
		print("EXT ",category," ",r.id," ",progress,"/",route.size()," m ",distance," lateral ",peak," height ",max_error," side ",contacts," airborne ",airborne," PASS ",ok," end ",car.position)
		if not ok:failures.append(category+" "+r.id)
		else:checked+=1;traveled+=distance
	print("EXIT CANDIDATE MATRIX ",category," passed ",checked," m ",traveled," failed ",failures)
	g.queue_free();await process_frame
	quit(0 if failures.is_empty() else 1)
