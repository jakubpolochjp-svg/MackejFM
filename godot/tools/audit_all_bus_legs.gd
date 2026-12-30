extends SceneTree
# Source-based bus envelope and visible source model are moved between
# adjacent archived stop projections on the real scene geometry. No NPCs,
# no live bus service, no teleport within a leg.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate();root.add_child(game);game.busy=true;await physics_frame
	var doc=JSON.parse_string(FileAccess.get_file_as_string("res://tools/bus_routes_study.json"));var f=FileAccess.open("res://tools/bus_routes_study.fm",FileAccess.READ)
	assert(doc is Dictionary and game.south.digest(FileAccess.get_file_as_bytes("res://tools/bus_routes_study.fm"))==doc.routeSHA256)
	var box=BoxShape3D.new();box.size=Vector3(2.70,2.50,12.13)
	var total=0.;var tests=[];var failures=0
	for line in doc.lines:
		if not line.has("samples"):continue
		var n=f.get_32();var coords=f.get_buffer(n*8).to_float32_array();var route=PackedVector3Array()
		for k in n:route.append(Vector3(coords[k*2],0,coords[k*2+1]))
		var legs=range(line.stops.size()-1)
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("--line=") and line.line!=arg.get_slice("=",1):legs=[]
		var bus=load("res://bus_model.gd").new();game.add_child(bus);assert(bus.initialize(line.line,Color(line.color),"Zkouška",true))
		for leg in legs:
			var first=int(line.stops[leg].at);var last=int(line.stops[leg+1].at);var prior=Vector3.INF;var traveled=0.;var hits=0;var frames=0;var max_grade=0.;var trace=[];var max_turn=0.;var prev_dir=Vector3.ZERO;var unsupported=0
			for i in range(first,last+1):
				var p=route[i];var rear=route[maxi(0,i-3)];var front=route[mini(n-1,i+3)]
				if (i-first)%20==0:game.prioritize(p);await physics_frame
				p.y=game.surface_height(p);rear.y=game.surface_height(rear);front.y=game.surface_height(front)
				var direction=(front-rear).normalized();var pose=Transform3D(Basis.looking_at(direction),p)
				if prev_dir.length_squared()>.8:max_turn=maxf(max_turn,absf(prev_dir.signed_angle_to(direction,Vector3.UP)))
				prev_dir=direction
				if not game.playable(p):unsupported+=1
				bus.transform=pose
				var query=PhysicsShapeQueryParameters3D.new();query.shape=box;query.transform=pose.translated_local(Vector3(0,1.58,0));query.collision_mask=1
				var contacts=game.get_world_3d().direct_space_state.intersect_shape(query,8)
				if not contacts.is_empty():
					hits+=1
					if hits<=3:print("BUS LEG CONTACT ",line.line," ",leg," step ",i," ",contacts[0].collider.get_path()," pos ",p)
				if prior.is_finite():traveled+=p.distance_to(prior)
				prior=p;frames+=1;max_grade=maxf(max_grade,absf(direction.y))
				if i%3==0:trace.append([p.x,p.y,p.z])
			if hits>0 or unsupported>0 or max_turn>deg_to_rad(20.):failures+=1
			total+=traveled;tests.append({"line":line.line,"leg":leg,"from":line.stops[leg].name,"to":line.stops[leg+1].name,"samples":frames,"length":traveled,"contacts":hits,"maxGradeSin":max_grade,"maxTurnDegPerSample":rad_to_deg(max_turn),"unsupported":unsupported,"trace":trace})
			print("BUS LEG ",line.line," ",line.stops[leg].name," -> ",line.stops[leg+1].name," metres ",traveled," contacts ",hits,"/",frames," max angle ",rad_to_deg(max_turn)," unsupported ",unsupported)
		bus.queue_free();await process_frame
	var path=OS.get_environment("BUS_LEG_TRACE")
	if not path.is_empty():var dest=FileAccess.open(path,FileAccess.WRITE);dest.store_string(JSON.stringify(tests));dest.close()
	print("BUS LEG clearance ",total,"m, ",failures," held legs; no traffic or live MHD yet")
	game.queue_free();await process_frame;quit()
