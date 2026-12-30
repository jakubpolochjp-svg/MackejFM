extends SceneTree
# Current registered/renderable coverage and the original public castle gate.
func _init():call_deferred("run")
var game
var hz=60
func point(x:float,z:float)->Vector3:return Vector3(x-1110,0.,z-1070)
func walk(target:Vector3)->bool:
	for step in hz*14:
		await physics_frame
		game.stream(game.player.position)
		var d=target-game.player.position;d.y=0.
		if d.length()<.22:
			for i in 12:
				if game.player.is_on_floor():break
				await physics_frame;game.motion(1./hz,0.,0.,false,false)
			return game.player.is_on_floor()
		game.heading=atan2(-d.x,-d.z);game.motion(1./hz,1.,0.,false,false)
	print("CASTLE BLOCK ",target," pos ",game.player.position)
	for i in game.player.get_slide_collision_count():
		var c=game.player.get_slide_collision(i)
		print("CONTACT ",c.get_collider().name," ",c.get_position()," ",c.get_normal())
	return false

func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	game=load("res://main.tscn").instantiate()
	root.add_child(game);await physics_frame;game.busy=true
	game.life.set_population_enabled(false)
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/zamecke_zone_qa.json"))
	var remaining={}
	for row in qa.records:
		if row.active and row.asset:remaining[row.id]=row
		else:assert(not row.active and not row.asset)
	assert(remaining.size()==135 and int(qa.count.total)==163 and int(qa.count.measured_shell_pending_facade)==3)
	var detail_faces=0;var textured=0;var mesh_count=0;var positions=[]
	var focus=Vector3.ZERO
	while not remaining.is_empty():
		assert(await game.settle(focus));await physics_frame
		positions.append([focus.x,focus.z])
		var checked=[]
		for id in remaining.keys():
			var row=game.by_id[id]
			if not game.resident.has(id) or not game.model_visible(id):continue
			var body=game.resident[id];var mesh=body.get_child(0).mesh
			assert(mesh.get_surface_count()>0,id)
			var n=0
			for i in mesh.get_surface_count():
				var a=mesh.surface_get_arrays(i)
				assert(a[Mesh.ARRAY_VERTEX].size()>0 and a[Mesh.ARRAY_INDEX].size()%3==0,id)
				assert(a[Mesh.ARRAY_NORMAL].size()==a[Mesh.ARRAY_VERTEX].size(),id)
				var mat=mesh.surface_get_material(i)
				if mat is StandardMaterial3D and mat.albedo_texture!=null:
					assert(mat.albedo_texture.get_width()>0 and mat.albedo_texture.get_height()>0)
					textured+=1
				n+=a[Mesh.ARRAY_INDEX].size()/3
			assert(n==int(row[5]),id+" registry mesh triangle count")
			detail_faces+=n;mesh_count+=1
			checked.append(id)
		for id in checked:remaining.erase(id)
		if not remaining.is_empty():
			var id=remaining.keys()[0];var row=game.by_id[id];focus=game.location(row)
		assert(not checked.is_empty(),"zone coverage stuck")
	print("ZONE actual runtime meshes ",mesh_count," triangles ",detail_faces," textured surfaces ",textured," focus points ",positions)
	# Exact original ZM_MODEL_ENTRY public gate, extended only along
	# original centerline to approach and exit; no unknown private interior.
	var a=point(1051.6,1052.97);var b=point(1039.7,1051.09)
	var dir=(b-a).normalized()
	var start=a-dir*1.6;var finish=b+dir*1.6
	assert(await game.settle((a+b)*.5));await physics_frame
	var castle=game.resident["BU.29274925"];assert(castle.get_child_count()>1)
	assert(game.by_id["BU.29274925"][5]==125137)
	# Public strip is clear but source side walls must remain physically solid.
	var across=Vector3(-dir.z,0.,dir.x)
	var middle=(a+b)*.5;middle.y=game.surface_height(middle)+1.2
	for side in [-1,1]:
		var ray=PhysicsRayQueryParameters3D.create(middle,middle+across*3.*side,1,[game.player.get_rid(),game.car.get_rid()])
		var wall=game.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not wall.is_empty() and wall.collider==castle and absf(wall.normal.y)<.2,"source castle passage side boundary "+str(side))
	var way=[]
	for i in 10:way.append(start.lerp(finish,float(i)/9.))
	var distances=[]
	for direction in 2:
		if direction==1:
			assert(await game.settle(Vector3(860,0,800)));assert(await game.settle((a+b)*.5));way.reverse()
		game.prioritize(way[0]);await physics_frame
		game.player.position=game.on_floor(way[0]);game.player.velocity=Vector3.ZERO;game.driving=false;game.player.visible=true;game.player.collision_layer=1;game.player.collision_mask=3
		var distance=0.
		for i in range(1,way.size()):
			var previous=game.player.position
			assert(await walk(way[i]),"source castle gate point "+str(i)+" actual "+str(game.player.position))
			distance+=previous.distance_to(game.player.position)
		distances.append(distance)
	print("PASS Zamecke 135 actual meshes, original castle gate in both directions after reload ",distances," at ",hz," Hz; remaining 28 facade-pending owners, including three measured shells")
	game.queue_free();await process_frame;quit()
