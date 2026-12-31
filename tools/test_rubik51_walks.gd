extends SceneTree
# CAD crossing axes and actual connected pedestrian links. Every direction
# uses the real walking controller, with physical support and barrier checks.
func _init():call_deferred("run")
func floor_at(g,xz):
	var q=PhysicsRayQueryParameters3D.create(Vector3(xz.x,5.,xz.y),Vector3(xz.x,-60.,xz.y),5,[g.player.get_rid(),g.car.get_rid()])
	q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	var only=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		if arg.begins_with("--route="):only=arg.get_slice("=",1)
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	g.life.set_population_enabled(false)
	var fixture=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik51_walks_qa.json"))
	var failures=[];var checked=0;var traveled=0.
	for w in fixture.crossings+fixture.links+fixture.journeys:
		if only!="" and not w.id.contains(only):continue
		for reverse in [false,true]:
			g.reset();g.prioritize(Vector3(540,-17,295));await physics_frame
			var points=w.xz.duplicate()
			if reverse:points.reverse()
			var route=PackedVector3Array()
			var miss=false;var length=0.;var prev_focus=Vector2.INF
			for j in range(points.size()-1):
				var a=Vector2(points[j][0],points[j][1]);var b=Vector2(points[j+1][0],points[j+1][1]);length+=a.distance_to(b)
				var n=maxi(2,ceili(a.distance_to(b)/.25))
				for i in range(n+1):
					if j>0 and i==0:continue
					var p=a.lerp(b,float(i)/n)
					if prev_focus.distance_to(p)>10.:
						g.prioritize(Vector3(p.x,0,p.y));await physics_frame;await physics_frame;prev_focus=p
					var hit=floor_at(g,p)
					if hit.is_empty():
						print("WALK51 SUPPORT MISS ",w.id," reverse ",reverse," ",p);miss=true;break
					if not route.is_empty() and absf(hit.position.y-route[-1].y)>1.0:
						print("WALK51 SUPPORT JUMP ",w.id," reverse ",reverse," ",p," y ",hit.position.y," previous ",route[-1]," collider ",hit.collider.name);miss=true;break
					route.append(hit.position)
				if miss:break
			if miss:
				failures.append(w.id+" support "+str(reverse));continue
			g.prioritize(route[0]);await physics_frame;await physics_frame
			g.driving=false;g.player.position=route[0]+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
			g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			var progress=0;var contact=0;var travel=0.;var height_error=0.;var lateral=0.;var stuck=0
			for step in int(hz*(length/1.6+10.)):
				await physics_frame
				var pos=g.player.position;g.stream(pos);var best=INF;var prev=progress
				for i in range(maxi(0,progress-2),mini(progress+12,route.size())):
					var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
					if gap<best:best=gap;progress=i
				if progress>=route.size()-2:break
				stuck=stuck+1 if prev==progress else 0
				if best>2. or stuck>hz*3:break
				var vec=route[mini(progress+5,route.size()-1)]-pos;g.heading=atan2(-vec.x,-vec.z)
				g.motion(dt,1.,0.,false,false);travel+=Vector2(g.player.position.x-pos.x,g.player.position.z-pos.z).length()
				height_error=maxf(height_error,absf(pos.y-route[progress].y));lateral=maxf(lateral,best)
				for i in g.player.get_slide_collision_count():
					if absf(g.player.get_slide_collision(i).get_normal().y)<.69:
						contact+=1
						if contact<=2:
							var col=g.player.get_slide_collision(i);print("WALK51 CONTACT ",w.id," ",col.get_collider().name," ",col.get_position()," ",col.get_normal()," shape ",col.get_collider_shape_index())
			var ok=progress>=route.size()-2 and height_error<.8 and lateral<1.0 and contact==0 and g.player.is_on_floor()
			print("WALK51 ",w.id," reverse ",reverse," ",progress,"/",route.size()," m ",travel," side ",contact," yerr ",height_error," lateral ",lateral," PASS ",ok," end ",g.player.position)
			if not ok:failures.append(w.id+" "+str(reverse))
			else:checked+=1;traveled+=travel
	print("WALK51 MATRIX ",hz," Hz passed ",checked," m ",traveled," failed ",failures)
	g.queue_free();await process_frame
	quit(0 if failures.is_empty() else 1)
