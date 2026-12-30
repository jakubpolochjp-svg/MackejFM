extends SceneTree
func _init():call_deferred("run")
var game
var hz=60
func pt(source):return Vector3(source[0]-1110,0.,source[1]-1070)
func walk(target,limit=12.):
	var initial=game.player.position
	for step in int(hz*limit):
		game.stream(game.player.position)
		var d=target-game.player.position;d.y=0.
		if d.length()<.22:
			# A short descending curb may leave the capsule airborne for a
			# frame. Let actual gravity land it rather than teleporting.
			for i in int(hz*.35):
				if game.player.is_on_floor():break
				game.stream(game.player.position);game.motion(1./hz,0.,0.,false,false);await physics_frame
			var gap=Vector2(game.player.position.x-target.x,game.player.position.z-target.z).length()
			if not game.player.is_on_floor() or gap>=.3:
				print("NEAR BUT UNSETTLED ",target," pos ",game.player.position," floor ",game.player.is_on_floor()," gap ",gap," ground ",game.surface_height(game.player.position))
				for k in game.player.get_slide_collision_count():
					var c=game.player.get_slide_collision(k);print("UNSETTLED CONTACT ",c.get_collider().name," ",c.get_normal()," ",c.get_position())
			return {"ok":game.player.is_on_floor() and gap<.3,"distance":game.player.position.distance_to(initial)}
		game.heading=atan2(-d.x,-d.z);game.motion(1./hz,1.,0.,false,false);await physics_frame
	var p=game.player.position;print("BLOCK target ",target," actual ",p)
	for i in game.player.get_slide_collision_count():
		var c=game.player.get_slide_collision(i);print("CONTACT ",c.get_collider().name," ",c.get_position()," ",c.get_normal())
	return {"ok":false,"distance":p.distance_to(initial)}
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame;game.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/mistek_west_arcades_qa.json"))
	var focus=Vector3(-465.,0.,1150.);assert(await game.settle(focus));await physics_frame
	var total=0;var original_collision=0
	for model in data.objects:
		var id:String=model.id;assert(game.model_visible(id) and game.replacement_mask.get_pixel(int(model.slot),0).r>.5,id)
		assert(game.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+id+".fm"))=="inline:"+model.packedSHA256,id)
		var m=game.resident[id].get_child(0).mesh
		for i in m.get_surface_count():total+=m.surface_get_array_index_len(i)/3
		var cell_str=model.ownerBlocks[0].split("_");var block=game.east.live[Vector2i(int(cell_str[1]),int(cell_str[2]))]
		var child=block.get_node("Source_"+id.replace(".","_"));assert(child.shape is ConcavePolygonShape3D)
		original_collision+=child.shape.get_faces().size()/3
	assert(total==23370 and original_collision==23370)
	var success=0;var failures=[];var distance=0.
	for row in data.sourceArcadeRoutes:
		for bay in row.bays:
			assert(bay.free);var start=pt(bay.entry);var end=pt(bay.inside)
			game.prioritize(start);await physics_frame;game.driving=false;game.player.position=game.on_floor(start);game.player.velocity=Vector3.ZERO
			for i in 12:game.motion(1./hz,0.,0.,false,false);await physics_frame
			var enter=await walk(end,6.)
			if enter.ok:
				var leave=await walk(start,6.)
				if leave.ok:success+=1;distance+=enter.distance+leave.distance
				else:failures.append([row.id,bay.u,"exit"])
			else:failures.append([row.id,bay.u,"entry"])
			print("WEST BAY ",row.id," ",bay.u," enter ",enter.ok," successful ",success)
	print("WEST ENTRIES ",success,"/24, failures ",failures)
	assert(success==24,"unresolved original west bays "+str(failures))
	# Walk one connected original public western arcade section; the
	# south-most separated Trzni 23 site is validated by its bay.
	var plans=[]
	for row in data.sourceArcadeRoutes:
		if int(row.id)!=47636550:plans.append(row)
	plans.sort_custom(func(a,b):return a.samples[0].pos[1]<b.samples[0].pos[1])
	var way=[]
	for row in plans:
		var samples=row.samples.duplicate();samples.reverse()
		for q in samples:
			if not q.free:continue
			var target=pt(q.pos)
			if way.is_empty() or way[-1].distance_to(target)>.5:way.append(target)
	game.prioritize(way[0]);await physics_frame;game.player.position=game.on_floor(way[0]);game.player.velocity=Vector3.ZERO
	for i in 12:game.motion(1./hz,0.,0.,false,false);await physics_frame
	var walked=0.
	for i in range(1,way.size()):
		var result=await walk(way[i],5.)
		if not result.ok:print("WEST CORRIDOR BLOCK index ",i," / ",way.size()," ",way[i]);assert(result.ok)
		walked+=result.distance
	# Restore the distant fallback, then physically traverse the same
	# original public passage in the opposite direction after reloading.
	assert(await game.settle(Vector3.ZERO))
	for model in data.objects:assert(not game.resident.has(model.id) and game.replacement_mask.get_pixel(int(model.slot),0).r<.5)
	assert(await game.settle(focus))
	for model in data.objects:assert(game.model_visible(model.id) and game.replacement_mask.get_pixel(int(model.slot),0).r>.5)
	way.reverse();game.prioritize(way[0]);await physics_frame
	game.player.position=game.on_floor(way[0]);game.player.velocity=Vector3.ZERO
	for i in 12:game.motion(1./hz,0.,0.,false,false);await physics_frame
	var reversed=0.
	for i in range(1,way.size()):
		var result=await walk(way[i],5.)
		if not result.ok:print("WEST REVERSE BLOCK ",i," / ",way.size()," ",way[i]);assert(result.ok)
		reversed+=result.distance
	assert(reversed>100. and walked>100.)
	print("PASS original west reverse after reload ",reversed," m")
	print("PASS original west 12 buildings ",total," source collision faces; 24 bay in/out ",distance," m, actual connected original corridor ",walked,"m at ",hz," Hz")
	game.queue_free();await process_frame;quit()
