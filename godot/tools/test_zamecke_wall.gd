extends SceneTree
# Original castle retaining wall and safe route along the mapped lane.
func _init():call_deferred("run")
var game
var hz=60
func local(a:Array)->Vector3:return Vector3(a[0]-1110,0.,a[1]-1070)
func along(road:Array,s:float)->Vector3:
	var d=0.
	for i in range(1,road.size()):
		var a=local(road[i-1]);var b=local(road[i]);var length=a.distance_to(b)
		if d+length>=s:return a.lerp(b,(s-d)/length)
		d+=length
	return local(road.back())

func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	game=load("res://main.tscn").instantiate()
	root.add_child(game);await physics_frame;game.busy=true
	game.life.set_population_enabled(false)
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/zamecke_wall_qa.json"))
	var b=game.get_node("ZameckeRetainingWall")
	assert(b.get_child(0).mesh.surface_get_array_index_len(0)/3==5941)
	var road=qa.road
	assert(await game.settle(Vector3(-90,0,-65)));await physics_frame
	var rays=0;var walks=0
	for i in qa.segments.size():
		var seg=qa.segments[i];var A=local(seg.a);var B=local(seg.b);var q=(A+B)*.5
		var point=Vector2(q.x,q.z);var closest=Vector2.INF;var distance=INF
		for j in range(1,road.size()):
			var r0=local(road[j-1]);var r1=local(road[j])
			var near=Geometry2D.get_closest_point_to_segment(point,Vector2(r0.x,r0.z),Vector2(r1.x,r1.z))
			if near.distance_to(point)<distance:closest=near;distance=near.distance_to(point)
		var heading=Vector3(closest.x-q.x,0.,closest.y-q.z).normalized()
		var start=q+heading*1.6;var end=q-heading*.2
		start.y=(seg.y0+seg.y1)*.5-41.+1.;end.y=start.y
		var hit=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start,end,1,[game.player.get_rid(),game.car.get_rid()]))
		assert(not hit.is_empty() and hit.collider==b and absf(hit.normal.y)<.2,"source wall segment "+str(i))
		rays+=1
		if i in [2,9,16]:
			game.prioritize(start);await physics_frame
			game.player.position=game.on_floor(start);game.player.velocity=Vector3.ZERO;game.driving=false;game.player.visible=true;game.player.collision_layer=1;game.player.collision_mask=3
			game.heading=atan2(heading.x,heading.z)
			var stop=false
			for j in hz*2:
				await physics_frame;game.stream(game.player.position);game.motion(1./hz,1.,0.,false,false)
				for k in game.player.get_slide_collision_count():
					if game.player.get_slide_collision(k).get_collider()==b:stop=true
				if stop:break
			assert(stop,"actual wall contact "+str(i));walks+=1
	assert(rays==19 and walks==3)
	var way=[]
	for s in range(10,77):way.append(along(road,float(s)))
	for direction in 2:
		if direction==1:way.reverse()
		game.reset();game.life.set_population_enabled(false)
		var car=game.car
		game.prioritize(way[0]);await physics_frame;car.position=game.on_floor(way[0])+Vector3.UP*.1
		var forward=way[4]-way[0];car.rotation.y=atan2(-forward.x,-forward.z);game.player.position=car.position+car.basis.x*2
		game.interact();assert(game.driving)
		var progress=0;var stuck=0;var actual=0.;var side=0
		for j in hz*28:
			await physics_frame;game.stream(car.position)
			var p=car.position;var nearest=INF;var old=progress
			for k in range(maxi(0,progress-2),mini(way.size(),progress+8)):
				var d=Vector2(way[k].x-p.x,way[k].z-p.z).length()
				if d<nearest:nearest=d;progress=k
			if progress>=way.size()-2:break
			stuck=stuck+1 if old==progress else 0
			assert(stuck<hz*5 and nearest<4.,"road blocked "+str(progress)+" "+str(p))
			var target=way[mini(progress+5,way.size()-1)]-p
			var turn=wrapf(atan2(-target.x,-target.z)-car.rotation.y,-PI,PI)
			game.motion(1./hz,clampf((5.5-game.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
			actual+=Vector2(car.position.x-p.x,car.position.z-p.z).length()
			for k in car.get_slide_collision_count():
				if absf(car.get_slide_collision(k).get_normal().y)<.69:side+=1
		assert(progress>=way.size()-2 and side==0,"actual road route "+str(progress)+" contacts "+str(side))
		print("WALL ROAD ",direction," ",actual,"m no side contact")
	print("PASS original Zamecke retaining wall, 19 rays and 3 blocked walks plus road both directions ",hz," Hz")
	game.queue_free();await process_frame;quit()
