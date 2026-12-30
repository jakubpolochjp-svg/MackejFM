extends SceneTree
# Original public terrace floors and both physically usable ramp routes.
func _init():call_deferred("run")
var game
var hz=60
var frame:Dictionary
func point(u:float,v:float)->Vector3:
	return Vector3(frame.x+u*frame.dx+v*frame.dz-1110,0.,frame.z+u*frame.dz-v*frame.dx-1070)
func walk(target:Vector3)->bool:
	for step in hz*24:
		await physics_frame
		game.stream(game.player.position)
		var d=target-game.player.position;d.y=0.
		if d.length()<.23:
			for i in 12:
				if game.player.is_on_floor():break
				await physics_frame;game.motion(1./hz,0.,0.,false,false)
			return game.player.is_on_floor()
		game.heading=atan2(-d.x,-d.z);game.motion(1./hz,1.,0.,false,false)
	print("PUSTKY BLOCK ",target," pos ",game.player.position)
	for i in game.player.get_slide_collision_count():
		var c=game.player.get_slide_collision(i)
		print("CONTACT ",c.get_collider().name," ",c.get_position()," ",c.get_normal())
	return false

func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame;game.busy=true
	game.life.set_population_enabled(false)
	assert(game.pustky.valid)
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/zamecke_pustky_qa.json"))
	frame=qa.sourceFrame
	var focus=point(23.25,8.)
	assert(await game.settle(focus));await physics_frame
	var body=game.pustky.body
	var m=body.get_child(0).mesh;var faces=0
	for i in m.get_surface_count():faces+=m.surface_get_array_index_len(i)/3
	assert(faces==7510 and game.pustky.floor_faces.size()==7950)
	assert(body.get_child(1).mesh.surface_get_array_index_len(0)/3==198 and qa.collisionTriangles==5330)
	var probes=0;var max_error=0.
	for q in qa.probes:
		var x:float=q.xz[0];var z:float=q.xz[1];var expected:float=q.packedFloorY
		var height=game.pustky.height_at(x,z)
		assert(height!=null and absf(height-expected)<.025,"source floor height "+str(q))
		assert(absf(game.ground(x,z)-expected)<.025)
		max_error=maxf(max_error,absf(height-float(q.sourceY)))
		var from=Vector3(x,expected+.08,z);var to=Vector3(x,expected-.09,z)
		var ray=PhysicsRayQueryParameters3D.create(from,to,1,[game.player.get_rid(),game.car.get_rid()])
		var hit=game.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty() or hit.collider!=body:print("FLOOR DIAG ",q," hit ",hit)
		assert(not hit.is_empty() and hit.collider==body and absf(hit.position.y-expected)<.025,"actual physics floor "+str(q))
		probes+=1
	assert(probes==72)
	var route=[point(-2.2,.5),point(-2.2,8.),point(-2.2,14.2),point(1.5,14.2),point(44.5,14.2),point(48.8,14.2),point(48.8,8.),point(48.8,.5),point(44.,1.4),point(2.,1.4),point(-2.2,.5)]
	for direction in 2:
		if direction==1:route.reverse()
		game.player.position=game.on_floor(route[0]);game.player.velocity=Vector3.ZERO;game.driving=false;game.player.visible=true;game.player.collision_layer=1;game.player.collision_mask=3
		var length=0.
		for i in range(1,route.size()):
			var prev=game.player.position
			assert(await walk(route[i]),"park route segment "+str(i)+" actual "+str(game.player.position))
			length+=prev.distance_to(game.player.position)
		print("PUSTKY WALK ",direction," ",length,"m")
	# Walking across the actual retaining wall from the upper terrace is blocked.
	var start=point(23.25,2.7);var dest=point(23.25,6.2)
	game.player.position=game.on_floor(start);game.player.velocity=Vector3.ZERO
	var dir=(dest-start).normalized();game.heading=atan2(-dir.x,-dir.z)
	var blocked=false
	for i in hz*2:
		await physics_frame;game.motion(1./hz,1.,0.,false,false)
		for j in game.player.get_slide_collision_count():
			var hit=game.player.get_slide_collision(j)
			if hit.get_collider()==body and absf(hit.get_normal().y)<.69:blocked=true
		if blocked:break
	assert(blocked,"retaining wall blocks direct crossing")
	# Real slow car travel in both directions on both source ramps.
	assert(game.pustky.relocated_trees==1)
	var car_distances=[]
	for u in [-2.25,48.75]:
		for direction in 2:
			game.reset();game.life.set_population_enabled(false)
			start=point(u,.5 if direction==0 else 13.8)
			dest=point(u,13.8 if direction==0 else .5)
			game.prioritize(start);await physics_frame
			game.car.position=game.on_floor(start)+Vector3.UP*.1
			dir=(dest-start).normalized();game.car.rotation.y=atan2(-dir.x,-dir.z)
			game.player.position=game.car.position+game.car.basis.x*2
			game.interact();assert(game.driving)
			var side=0;var distance=0.
			for i in hz*12:
				await physics_frame;game.stream(game.car.position)
				var p=game.car.position;var d=dest-p;d.y=0.
				if d.length()<.8:break
				var turn=wrapf(atan2(-d.x,-d.z)-game.car.rotation.y,-PI,PI)
				game.motion(1./hz,clampf((3.2-game.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
				distance+=Vector2(game.car.position.x-p.x,game.car.position.z-p.z).length()
				for j in game.car.get_slide_collision_count():
					if absf(game.car.get_slide_collision(j).get_normal().y)<.69:side+=1
			assert(Vector2(game.car.position.x-dest.x,game.car.position.z-dest.z).length()<1.2 and side==0 and game.car.is_on_floor(),"actual car ramp "+str(u)+" "+str(direction)+" "+str(game.car.position)+" side "+str(side))
			car_distances.append(distance)
	print("PASS original Pustky, ",probes," physical floor probes, max source mismatch ",max_error,"m, both ramp loops, wall and both car ramps both directions ",car_distances,"m at ",hz," Hz")
	game.queue_free();await process_frame;quit()
