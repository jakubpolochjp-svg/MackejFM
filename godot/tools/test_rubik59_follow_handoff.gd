extends SceneTree
# Follow an actually moving local NPC from its old E/W endpoint into the
# already connected legacy loop while the real game populates local traffic.
# The NPC is a test-route seed, not a production teleport.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;var l=g.life;var fail=[];var checked=0;var total=0.
	var old_lens={3:858,1:867}
	for local_idx in [3,1]:
		l.set_population_enabled(false);g.reset();await physics_frame
		var idx=l.rubik_route_begin+local_idx;var route=l.lanes[idx];var h=l.rubik_handoffs[idx]
		assert(h.has("tailLengthM"))
		var start=old_lens[local_idx]-28
		g.prioritize(route[start]);await physics_frame;await physics_frame
		var car=g.car
		car.position=route[start]+Vector3.UP*.13
		var forward=(route[start+4]-route[start]).normalized()
		car.rotation.y=atan2(-forward.x,-forward.z);g.player.position=car.position+car.basis.x*2.
		g.interact();assert(g.driving)
		l.spawn_car(route,start+18,idx)
		var lead=l.vehicles[0];lead.cruise=7.6;var lead_order=lead.order
		var prior=l.rubik_handoff_count;l.set_population_enabled(true)
		await physics_frame
		var progress=start;var stuck=0;var hits=0;var contacts=0;var dist=0.;var peak=0.;var lead_cleared=false;var lead_alive=true;var n_yields=0;var end=int(h.openAt)+2
		for t in hz*400:
			await physics_frame;g.stream(car.position);g.train.tick(dt);g.local_life(dt)
			var pos=car.position;var best=INF;var prev_i=progress
			for i in range(maxi(start,progress-3),mini(progress+14,route.size())):
				var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
				if gap<best:best=gap;progress=i
			if not l.vehicles.has(lead) or lead.order!=lead_order:lead_alive=false
			if lead_alive and lead.route_index==int(h.legacyRoute):lead_cleared=true
			if progress>=end:break
			stuck=stuck+1 if prev_i==progress else 0
			if stuck>hz*90 or best>3.:
				print("FOLLOW STUCK ",local_idx," ",pos," progress ",progress," lead_alive ",lead_alive," cleared ",lead_cleared)
				break
			var near=route[mini(progress+3,route.size()-1)]-pos
			var later=route[mini(progress+10,route.size()-1)]-pos
			var turn=wrapf(atan2(-near.x,-near.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var speed_target=lerpf(9.,3.1,smoothstep(.04,.40,bend))
			if absf(turn)>.35:speed_target=minf(speed_target,2.3)
			var unimpeded=speed_target
			for a in l.vehicles:
				var delta=car.to_local(a.root.position);var along=-delta.z
				if along>0. and along<20. and absf(delta.x)<2.05 and absf(delta.y)<2.1:
					speed_target=minf(speed_target,maxf(0.,(along-5.8)*.8))
				if delta.length()<23. and absf(delta.y)<2.1:
					for q in range(progress+2,mini(route.size()-2,progress+22),2):
						var travel=pos.distance_to(route[q])
						var pp=Transform3D(Basis.looking_at((route[q+1]-route[q]).normalized()),route[q]+Vector3.UP*.15)
						if l.overlaps(pp,a.root.transform):
							speed_target=minf(speed_target,maxf(0.,(travel-5.3)*.8));break
						if a.speed<.5:continue
						var our_time=travel/maxf(2.,g.speed)
						var conflict=false
						for off in range(0,19,2):
							if absf(off/maxf(2.,a.speed)-our_time)<1.6 and l.overlaps(pp,l.route_pose(a,float(off))):conflict=true;break
						if conflict:
							speed_target=minf(speed_target,maxf(0.,(travel-5.8)*.75));break
			for a in l.walkers:
				var delta=car.to_local(a.root.position)
				if -delta.z>0 and -delta.z<8 and absf(delta.x)<1.4 and absf(delta.y)<2.1:speed_target=minf(speed_target,maxf(0.,(-delta.z-3.)*.8))
			if speed_target<unimpeded:n_yields+=1
			var steer=-atan(2.*2.686*sin(turn)/maxf(1.,Vector2(near.x,near.z).length()))/.53
			g.motion(dt,clampf((speed_target-g.speed)*.9,-1.,1.),clampf(steer,-1.,1.),false,false)
			dist+=Vector2(car.position.x-pos.x,car.position.z-pos.z).length();peak=maxf(peak,best)
			for i in car.get_slide_collision_count():
				var col=car.get_slide_collision(i)
				if col.get_collider() is AnimatableBody3D and col.get_collider().collision_layer==2:contacts+=1
				if absf(col.get_normal().y)<.69:hits+=1
		var ok=progress>=end and lead_cleared and contacts==0 and hits==0 and peak<1.8
		print("EW FOLLOW ",hz," local ",local_idx," progress ",progress,"/",end," lead cleared ",lead_cleared," alive ",lead_alive," distance ",dist," yields ",n_yields," npc contacts ",contacts," side ",hits," peak lateral ",peak," PASS ",ok)
		if ok:checked+=1;total+=dist
		else:fail.append([local_idx,progress,lead_cleared,contacts,hits,peak])
	print("EW FOLLOW MATRIX ",hz," checked ",checked," meters ",total," failures ",fail)
	g.queue_free();await process_frame;quit(0 if checked==2 and fail.is_empty() else 1)
