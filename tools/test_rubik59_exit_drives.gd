extends SceneTree
# Drive the actual player car over staged E/W continuation tracks.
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
	var captured=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("RUBIK_EW_CAPTURE")))
	var fails=[];var checked=0;var traveled=0.
	for k in fixture.routes.size():
		var r=fixture.routes[k];var raw=captured.routes[k]
		if not raw.pass: fails.append([r.id,"capture failed"]);continue
		g.reset();await physics_frame
		var route=PackedVector3Array()
		var old=g.life.lanes[g.life.rubik_route_begin+int(r.localRouteIndex)]
		for i in range(old.size()-25,old.size()-1):
			route.append(old[i]-Vector3.UP*.024)
			route.append(old[i].lerp(old[i+1],.5)-Vector3.UP*.024)
		for p in raw.points:route.append(Vector3(p[0],p[1]-.024,p[2]))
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
		print("EW DRIVE ",hz," ",r.id," ",progress,"/",route.size()," m ",distance," lateral ",peak," height ",max_error," side ",contacts," airborne ",airborne," PASS ",ok," end ",car.position)
		if not ok:fails.append([r.id,progress,car.position])
		else:checked+=1;traveled+=distance
	print("EW DRIVE MATRIX ",hz," checked ",checked," meters ",traveled," failures ",fails)
	g.queue_free();await process_frame;quit(0 if checked==4 and fails.is_empty() else 1)
