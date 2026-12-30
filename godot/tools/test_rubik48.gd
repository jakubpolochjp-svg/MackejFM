extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik_legacy_qa.json"));assert(g.has_node("RubikLegacyPlate") and g.has_node("RubikLegacyStructures"))
	var total=0.;var tests=0
	var fix=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik48_qa.json"))
	var upper=report.routes["27560147"]+fix.railBridgeRoute.slice(1)
	var reverse=upper.duplicate();reverse.reverse()
	var fixtures=[report.routes["166981679"],report.routes["166981685"],upper,reverse]
	assert(g.get_node("RubikLegacyPlate").has_node("rubik48_infill"))
	assert((g.has_node("rubik48_paving") and g.has_node("rubik48_paint")) or (g.has_node("rubik49_surface") and (g.has_node("rubik49_paint") or g.has_node("rubik50_cad_paint"))))
	for index in fixtures.size():
		var coords=fixtures[index];var route=PackedVector3Array()
		for q in coords:route.append(Vector3(q[0],q[1],q[2]))
		g.reset();g.prioritize(route[0]);await physics_frame
		var car=g.car;car.position=route[0]+Vector3.UP*.15
		var forward=route[mini(4,route.size()-1)]-route[0];car.rotation.y=atan2(-forward.x,-forward.z);g.player.position=car.position+car.basis.x*2;g.interact();assert(g.driving)
		car.test_move(car.transform,Vector3.DOWN*.45)
		var progress=0;var stuck=0;var contacts=0;var distance=0.;var height_error=0.;var air=0
		for step in int(hz*65):
			await physics_frame;g.stream(car.position)
			var pos=car.position;var best=INF;var prev=progress
			for i in range(maxi(0,progress-2),mini(progress+8,route.size())):
				var gap=Vector2(pos.x-route[i].x,pos.z-route[i].z).length()
				if gap<best:best=gap;progress=i
			if progress>=route.size()-3:break
			stuck=stuck+1 if prev==progress else 0
			if stuck>hz*5 or best>5.:break
			var target=route[mini(progress+4,route.size()-1)]-pos
			var turn=wrapf(atan2(-target.x,-target.z)-car.rotation.y,-PI,PI)
			g.motion(dt,clampf((5.5-g.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
			distance+=Vector2(car.position.x-pos.x,car.position.z-pos.z).length();height_error=maxf(height_error,absf(car.position.y-route[progress].y))
			if not car.is_on_floor():air+=1
			for i in car.get_slide_collision_count():
				var collision=car.get_slide_collision(i)
				if absf(collision.get_normal().y)<.69:contacts+=1
		print("RUBIK ",index," progress ",progress,"/",route.size()," distance ",distance," contacts ",contacts," elevation difference ",height_error," airborne ",air," car ",car.position)
		assert(progress>=route.size()-3 and contacts==0 and height_error<1.6,"Rubik physical level regression "+str(index))
		total+=distance;tests+=1
	print("PASS Rubik upper connection and lower tunnel in both directions; ",tests," routes, ",total," m actual movement, rate ",hz)
	g.queue_free();await process_frame;for i in 12:await process_frame
	quit()
