extends SceneTree
# Physical route following, no teleport after each start. Ground and deck
# support are queried from the active world; isolated traffic-free test.
func _init():call_deferred("run")
func floor_at(g,xz,lower=false,expected=0.):
	var a=Vector3(xz[0],expected+1. if lower else 5.,xz[1])
	var b=Vector3(xz[0],expected-1. if lower else -60.,xz[1])
	var query=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()])
	query.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(query)

func run():
	var hz=60
	var category="all"
	var only=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		if arg.begins_with("--vehicle="):category=arg.get_slice("=",1)
		if arg.begins_with("--route="):only=arg.get_slice("=",1)
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	g.life.set_population_enabled(false)
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik50_movement_qa.json"))
	var failures=[];var checked=0;var traveled=0.
	if category!="walk":
		for mode in ["car","motorcycle"]:
			if category!="all" and category!=mode:continue
			for r in fixture.routes:
				if only!="" and r.id!=only:continue
				g.reset();g.prioritize(Vector3(540,-17,295));await physics_frame
				var route=PackedVector3Array()
				var points=r.xz if r.level=="upper" else r.xyz
				for p in points:
					var xz=p if r.level=="upper" else [p[0],p[2]]
					var hit=floor_at(g,xz,r.level=="lower",0. if r.level=="upper" else p[1])
					if hit.is_empty():
						print("ROUTE SUPPORT MISS ",mode," ",r.id," ",xz);break
					route.append(hit.position)
				if route.size()!=points.size():
					failures.append(mode+" "+r.id+" support");continue
				var car=g.car
				car.position=route[0]+Vector3.UP*.15
				var forward=route[mini(4,route.size()-1)]-route[0]
				car.rotation.y=atan2(-forward.x,-forward.z);g.player.position=car.position+car.basis.x*2.
				g.interact()
				if not g.driving:failures.append(mode+" "+r.id+" entry");continue
				if mode=="motorcycle":g.set_motorcycle(true)
				await physics_frame
				var progress=0;var stuck=0;var contacts=0;var distance=0.;var max_error=0.;var peak=0.
				for step in hz*65:
					await physics_frame;g.stream(car.position)
					var pos=car.position;var best=INF;var prev=progress
					for i in range(maxi(0,progress-3),mini(progress+12,route.size())):
						var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
						if gap<best:best=gap;progress=i
					if progress>=route.size()-2:break
					stuck=stuck+1 if prev==progress else 0
					if stuck>hz*5 or best>3.:break
					var target=route[mini(progress+(5 if r.level=="upper" else 3),route.size()-1)]-pos
					var turn=wrapf(atan2(-target.x,-target.z)-car.rotation.y,-PI,PI)
					var speed_target=3.1 if absf(turn)<.35 else 2.3
					var steer_command=-turn*2.7
					if mode=="car":
						steer_command=-atan(2.*2.686*sin(turn)/maxf(1.,Vector2(target.x,target.z).length()))/.53
					g.motion(dt,clampf((speed_target-g.speed)*.9,-1.,1.),clampf(steer_command,-1.,1.),false,false)
					distance+=Vector2(car.position.x-pos.x,car.position.z-pos.z).length()
					max_error=maxf(max_error,absf(pos.y-route[progress].y));peak=maxf(peak,best)
					for i in car.get_slide_collision_count():
						if absf(car.get_slide_collision(i).get_normal().y)<.69:
							contacts+=1
							if contacts<=2:
								var col=car.get_slide_collision(i);print("CONTACT ",col.get_collider().name," ",col.get_position()," ",col.get_normal()," shape ",col.get_collider_shape_index())
				var ok=progress>=route.size()-2 and contacts==0 and max_error<1. and peak<1.8
				print("MOVE ",mode," ",r.id," ",progress,"/",route.size()," m ",distance," lateral ",peak," height ",max_error," side ",contacts," PASS ",ok," end ",car.position)
				if not ok:failures.append(mode+" "+r.id)
				else:checked+=1;traveled+=distance
	if category=="all" or category=="walk":
		for w in fixture.walks:
			for reverse in [false,true]:
				g.reset();g.prioritize(Vector3(540,-17,295));await physics_frame
				var a=Vector2(w.xz[0][0],w.xz[0][1]);var b=Vector2(w.xz[1][0],w.xz[1][1])
				if reverse:
					var c=a;a=b;b=c
				var route=PackedVector3Array();var n=maxi(2,ceili(a.distance_to(b)/.25))
				for i in range(n+1):
					var p=a.lerp(b,float(i)/n);var hit=floor_at(g,[p.x,p.y])
					if hit.is_empty():break
					route.append(hit.position)
				if route.size()!=n+1:
					failures.append("walk "+w.id+" support");continue
				g.driving=false;g.player.position=route[0]+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
				g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
				var progress=0;var contact=0;var travel=0.;var height_error=0.
				for step in hz*24:
					await physics_frame
					var pos=g.player.position;var best=INF
					for i in range(maxi(0,progress-2),mini(progress+12,route.size())):
						var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
						if gap<best:best=gap;progress=i
					if progress>=route.size()-2:break
					if best>2.:break
					var vec=route[mini(progress+5,route.size()-1)]-pos;g.heading=atan2(-vec.x,-vec.z)
					g.motion(dt,1.,0.,false,false);travel+=Vector2(g.player.position.x-pos.x,g.player.position.z-pos.z).length()
					height_error=maxf(height_error,absf(pos.y-route[progress].y))
					for i in g.player.get_slide_collision_count():
						if absf(g.player.get_slide_collision(i).get_normal().y)<.69:contact+=1
				var ok=progress>=route.size()-2 and height_error<.8 and g.player.is_on_floor()
				print("WALK ",w.id," reverse ",reverse," ",progress,"/",route.size()," m ",travel," side ",contact," yerr ",height_error," PASS ",ok," end ",g.player.position)
				if not ok:failures.append("walk "+w.id+" "+str(reverse))
				else:checked+=1;traveled+=travel
	print("MOVEMENT MATRIX ",category," passed ",checked," m ",traveled," failed ",failures)
	g.queue_free();await process_frame
	quit(0 if failures.is_empty() else 1)
