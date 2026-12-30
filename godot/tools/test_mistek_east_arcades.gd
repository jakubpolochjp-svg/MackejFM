extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/mistek_east_arcades_qa.json"))
	var focus=Vector3(-450.,0.,1145.);assert(await g.settle(focus));await physics_frame
	var total=0;var original_collision=0
	for model in data.objects:
		var id:String=model.id;assert(g.model_visible(id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5,id)
		assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+id+".fm"))=="inline:"+model.packedSHA256,id)
		var m=g.resident[id].get_child(0).mesh
		for i in m.get_surface_count():total+=m.surface_get_array_index_len(i)/3
		var cell_str=model.ownerBlocks[0].split("_");var block=g.east.live[Vector2i(int(cell_str[1]),int(cell_str[2]))]
		var child=block.get_node("Source_"+id.replace(".","_"));assert(child.shape is ConcavePolygonShape3D)
		original_collision+=child.shape.get_faces().size()/3
	assert(total==2145 and original_collision==2145)
	var success=0;var distance=0.
	for row in data.sourceArcadeRoutes:
		for bay in row.bays:
			assert(bay.originalFree)
			var start=Vector3(bay.start[0]-1110,0,bay.start[1]-1070)
			var end=Vector3(bay.end[0]-1110,0,bay.end[1]-1070)
			g.prioritize(start);await physics_frame;g.driving=false;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO
			for i in 12:g.motion(1./hz,0.,0.,false,false);await physics_frame
			var initial=g.player.position
			var d=end-start;d.y=0.;g.heading=atan2(-d.x,-d.z)
			for i in hz*4:
				if Vector2(g.player.position.x,g.player.position.z).distance_to(Vector2(end.x,end.z))<.2:break
				g.motion(1./hz,1.,0.,false,false);await physics_frame
			var gap=Vector2(g.player.position.x,g.player.position.z).distance_to(Vector2(end.x,end.z))
			print("BAY ",row.id," ",bay.u," start ",initial," end ",g.player.position," gap ",gap," floor ",g.player.is_on_floor())
			for i in g.player.get_slide_collision_count():
				var c=g.player.get_slide_collision(i);print("contact ",c.get_collider().name," ",c.get_position()," ",c.get_normal())
			if gap<.22 and g.player.is_on_floor():success+=1;distance+=g.player.position.distance_to(initial)
	assert(success==6,"actual public through arcade bay entries "+str(success)+"/6")
	# The original free corridor joins both doorways behind the front posts.
	# Traverse that continuous interior and step back out, without teleport.
	var crossed=0
	for row in data.sourceArcadeRoutes:
		var points=[]
		for coords in [row.bays[0].start,row.bays[0].end,row.bays[1].end,row.bays[1].start]:
			points.append(Vector3(coords[0]-1110,0.,coords[1]-1070))
		g.prioritize(points[0]);await physics_frame
		g.player.position=g.on_floor(points[0]);g.player.velocity=Vector3.ZERO
		for i in 12:g.motion(1./hz,0.,0.,false,false);await physics_frame
		for target in points.slice(1):
			var reached=false
			for step in hz*12:
				var d=target-g.player.position;d.y=0.
				if d.length()<.22:reached=true;break
				g.heading=atan2(-d.x,-d.z);g.motion(1./hz,1.,0.,false,false);await physics_frame
			assert(reached and g.player.is_on_floor(),"source corridor "+str(row.id)+" target "+str(target)+" actual "+str(g.player.position))
		crossed+=1
	assert(crossed==3)
	# Verify both directions after unloading from the square. Fallback masks
	# must return to zero and the exact passage shapes reappear with the sector.
	assert(await g.settle(Vector3.ZERO))
	for model in data.objects:assert(not g.resident.has(model.id) and g.replacement_mask.get_pixel(int(model.slot),0).r<.5)
	assert(await g.settle(focus))
	for model in data.objects:assert(g.model_visible(model.id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5)
	for row in data.sourceArcadeRoutes:
		var points=[]
		for coords in [row.bays[1].start,row.bays[1].end,row.bays[0].end,row.bays[0].start]:
			points.append(Vector3(coords[0]-1110,0.,coords[1]-1070))
		g.prioritize(points[0]);await physics_frame
		g.player.position=g.on_floor(points[0]);g.player.velocity=Vector3.ZERO
		for i in 12:g.motion(1./hz,0.,0.,false,false);await physics_frame
		for target in points.slice(1):
			var reached=false
			for step in hz*12:
				var d=target-g.player.position;d.y=0.
				if d.length()<.22:reached=true;break
				g.heading=atan2(-d.x,-d.z);g.motion(1./hz,1.,0.,false,false);await physics_frame
			assert(reached and g.player.is_on_floor(),"source reverse corridor "+str(row.id))
		crossed+=1
	assert(crossed==6)
	print("PASS original three east/south arcade buildings ",total," source collision faces; six actual entries and six continuous traversals including reverse after reload ",distance," m at ",hz," Hz")
	g.queue_free();await process_frame;quit()
