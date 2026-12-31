extends SceneTree
# Drive the actual player car along the active stage59 E/W continuation tracks.
# Original stage55 lengths delimit the new section; no missing local ray capture required.
# Source links and floor rays alone are not acceptance.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik59_east_west_exit_candidates.json"))
	var old_file=FileAccess.open("res://world/rubik55_traffic.fm",FileAccess.READ)
	var old_lengths=[]
	while old_file.get_position()<old_file.get_length():
		var length=old_file.get_32();old_lengths.append(length);old_file.seek(old_file.get_position()+length*12)
	var fails=[];var checked=0;var traveled=0.
	for k in fixture.routes.size():
		var r=fixture.routes[k]
		g.reset();await physics_frame
		var route=PackedVector3Array()
		var idx=int(r.localRouteIndex)
		var active=g.life.lanes[g.life.rubik_route_begin+idx]
		assert(active.size()>int(old_lengths[idx])+500)
		for i in range(int(old_lengths[idx])-25,active.size()):
			var p=active[i]-Vector3.UP*.024
			if route.is_empty() or route[-1].distance_to(p)>.08:route.append(p)
		g.prioritize(route[0]);await physics_frame;await physics_frame
		var car=g.car
		car.position=route[0]+Vector3.UP*.15
		var forward=route[4]-route[0]
		car.rotation.y=atan2(-forward.x,-forward.z);g.player.position=car.position+car.basis.x*2.
		g.interact()
		if not g.driving:fails.append([r.id,"entry"]);continue
		await physics_frame
		var progress=0;var stuck=0;var contacts=0;var distance=0.;var max_error=0.;var peak=0.;var airborne=0
		var max_steps=int(hz*(r.newLengthM/2.1+90.))
		for step in max_steps:
			await physics_frame;g.stream(car.position)
			var pos=car.position;var best=INF;var prev_i=progress
			for i in range(maxi(0,progress-3),mini(progress+14,route.size())):
				var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
				if gap<best:best=gap;progress=i
			if progress>=route.size()-2:break
			stuck=stuck+1 if prev_i==progress else 0
			if stuck>hz*6 or best>3.:break
			var near=route[mini(progress+5,route.size()-1)]-pos
			var later=route[mini(progress+15,route.size()-1)]-pos
			var turn=wrapf(atan2(-near.x,-near.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var speed_target=lerpf(8.,3.1,smoothstep(.04,.40,bend))
			if absf(turn)>.35:speed_target=minf(speed_target,2.3)
			var steer=-atan(2.*2.686*sin(turn)/maxf(1.,Vector2(near.x,near.z).length()))/.53
			g.motion(dt,clampf((speed_target-g.speed)*.9,-1.,1.),clampf(steer,-1.,1.),false,false)
			distance+=Vector2(car.position.x-pos.x,car.position.z-pos.z).length()
			max_error=maxf(max_error,absf(pos.y-route[progress].y));peak=maxf(peak,best)
			if not car.is_on_floor():airborne+=1
			for i in car.get_slide_collision_count():
				if absf(car.get_slide_collision(i).get_normal().y)<.69:
					contacts+=1
					if contacts<=3:
						var col=car.get_slide_collision(i);print("EW CONTACT ",r.id," ",col.get_collider().name," ",col.get_position()," ",col.get_normal()," shape ",col.get_collider_shape_index()," route at ",progress)
		var ok=progress>=route.size()-2 and contacts==0 and max_error<1. and peak<1.8
		print("ACTIVE EW DRIVE ",hz," ",r.id," ",progress,"/",route.size()," m ",distance," lateral ",peak," height ",max_error," side ",contacts," airborne ",airborne," PASS ",ok," end ",car.position)
		if not ok:fails.append([r.id,progress,car.position])
		else:checked+=1;traveled+=distance
	print("ACTIVE EW DRIVE MATRIX ",hz," checked ",checked," meters ",traveled," failures ",fails)
	g.queue_free();await process_frame;quit(0 if checked==4 and fails.is_empty() else 1)
