extends SceneTree
# Seven directional lane trajectories from the supplied photo trace. Physics
# samples the real runtime support, not just the offline trace coordinates.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik49_qa.json"))
	assert((g.has_node("rubik49_paint") or g.has_node("rubik50_cad_paint")) and g.has_node("rubik49_surface") and g.has_node("RubikTunnelLights"))
	assert(data.laneProfiles.north.labels==["right","straight","left","opposing"])
	assert(data.laneProfiles.southAtStop.labels==["opposing","left","straight"])
	assert(data.laneProfiles.southBridge.labels==["opposing","straight"])
	var rays=0;var total=0.;var tests=0
	for key in data.laneSamples:
		var coords=data.laneSamples[key];var route=PackedVector3Array()
		for j in range(coords.size()-1):
			var a=Vector3(coords[j][0],coords[j][1],coords[j][2])
			var b=Vector3(coords[j+1][0],coords[j+1][1],coords[j+1][2])
			var steps=maxi(1,ceili(a.distance_to(b)/.6))
			for i in steps:
				var p=a.lerp(b,float(i)/steps)
				var hit=g.bridge_at(p)
				if hit.is_empty() or absf(hit.position.y-p.y)>.6:
					print("LANE SUPPORT MISS ",key," ",p," ",hit)
					quit(1);return
				route.append(Vector3(p.x,hit.position.y,p.z));rays+=1
		var point=coords.back()
		route.append(Vector3(point[0],point[1],point[2]))
		g.reset();g.prioritize(route[0]);await physics_frame
		var car=g.car;car.position=route[0]+Vector3.UP*.15
		var forward=route[mini(4,route.size()-1)]-route[0];car.rotation.y=atan2(-forward.x,-forward.z);g.player.position=car.position+car.basis.x*2.
		g.interact();assert(g.driving)
		var progress=0;var stuck=0;var contacts=0;var distance=0.;var max_error=0.;var peak=0.
		for step in int(hz*20):
			await physics_frame;g.stream(car.position)
			var pos=car.position;var best=INF;var prev=progress
			for i in range(maxi(0,progress-2),mini(progress+8,route.size())):
				var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
				if gap<best:best=gap;progress=i
			if progress>=route.size()-2:break
			stuck=stuck+1 if prev==progress else 0
			if stuck>hz*4 or best>3.:break
			var target=route[mini(progress+3,route.size()-1)]-pos
			var turn=wrapf(atan2(-target.x,-target.z)-car.rotation.y,-PI,PI)
			g.motion(dt,clampf((3.2-g.speed)*.9,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
			distance+=Vector2(car.position.x-pos.x,car.position.z-pos.z).length();max_error=maxf(max_error,absf(pos.y-route[progress].y));peak=maxf(peak,best)
			for i in car.get_slide_collision_count():
				if absf(car.get_slide_collision(i).get_normal().y)<.69:contacts+=1
		print("LANE ",key," progress ",progress,"/",route.size()," distance ",distance," lateral ",peak," height ",max_error," side contacts ",contacts)
		if progress<route.size()-2 or contacts!=0 or max_error>.9 or peak>1.8:quit(1);return
		tests+=1;total+=distance
	print("PASS ",tests," traced directional lanes, ",rays," support rays, ",total," m at ",hz," Hz; cross-sections 4 / 3 / 2")
	g.queue_free();await process_frame;quit()
