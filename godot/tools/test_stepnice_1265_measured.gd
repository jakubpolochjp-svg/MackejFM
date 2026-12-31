extends SceneTree
# Seven measured roof planes and physically solid exterior only. Do not
# treat this as verified facade or imply entry/interior.
func _init():call_deferred("run")
func cast(g,a,b):
	var q=PhysicsRayQueryParameters3D.create(a,b,1,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_measured_shells.fm"))
	var base=data.blocks["block_9_10"];assert(base.id=="BU.29275440" and base.completeBlockRows.size()==1)
	var row=base.completeBlockRows[0];assert(row.id=="BU.29274926" and row.status=="MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING")
	assert(not g.by_id.has(row.id) and not g.by_id.has(base.id))
	assert(g.find_children("block_9_10","MeshInstance3D",true,false).is_empty())
	var body:StaticBody3D=g.get_node("Measured_BU_29274926");var neighbor:StaticBody3D=g.get_node("Measured_BU_29275440");assert(body.get_child_count()==2 and neighbor.get_child_count()==2)
	var mesh:ArrayMesh=body.get_child(0).mesh;assert(mesh.get_surface_count()==3)
	var triangles=0
	for i in mesh.get_surface_count():
		var a=mesh.surface_get_arrays(i);assert(a[Mesh.ARRAY_VERTEX].size()>0 and a[Mesh.ARRAY_INDEX].size()/3==int(row.surfaceTriangles[i]))
		var mat=mesh.surface_get_material(i);assert(mat is StandardMaterial3D and mat.albedo_texture!=null and mat.albedo_texture.get_width()==128)
		assert(mat.roughness>.85 and mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
		triangles+=a[Mesh.ARRAY_INDEX].size()/3
	assert(triangles==112)
	var focus=body.position;assert(await g.settle(focus));await physics_frame
	var errors=[];var max_delta=0.;var rays=0
	for r in row.roofProbes:
		var x=float(r.xz[0]);var z=float(r.xz[1]);var y=float(r.roofY)
		g.prioritize(Vector3(x,y,z));await physics_frame;await physics_frame
		var h=cast(g,Vector3(x,y+3.,z),Vector3(x,y-2.,z))
		if h.is_empty() or h.collider!=body:errors.append([r.tier,"roof collider",h]);continue
		var delta=absf(h.position.y-y);max_delta=maxf(max_delta,delta)
		if delta>.025:errors.append([r.tier,"roof delta",delta])
		rays+=1;print("STEP1265 ROOF ",r.tier," measured ",y," actual ",h.position.y," m")
	# Preserve existing measured neighboring owner exactly.
	var q=base.roofProbeXZ;var nY=float(base.roofProbeY)
	g.prioritize(Vector3(q[0],nY,q[1]));await physics_frame;await physics_frame
	var old=cast(g,Vector3(q[0],nY+3.,q[1]),Vector3(q[0],nY-2.,q[1]))
	assert(not old.is_empty() and old.collider==neighbor and absf(old.position.y-nY)<.025)
	var probe=row.wallProbeXZ;var start=Vector3(probe[0][0],0.,probe[0][1]);start.y=g.surface_height(start)+1.2
	var end=Vector3(probe[1][0],start.y,probe[1][1])
	g.prioritize(start);await physics_frame;await physics_frame
	var wall=cast(g,start,end)
	assert(not wall.is_empty() and wall.collider==body and absf(wall.normal.y)<.2,"new shell wall "+str(wall))
	g.driving=false;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO
	var dir=end-start;dir.y=0.;dir=dir.normalized();g.heading=atan2(-dir.x,-dir.z)
	var hit=false
	for i in int(hz*3.):
		await physics_frame;g.stream(g.player.position);g.motion(1./hz,1.,0.,false,false)
		for j in g.player.get_slide_collision_count():
			if g.player.get_slide_collision(j).get_collider()==body and absf(g.player.get_slide_collision(j).get_normal().y)<.69:hit=true
		if hit:break
	assert(hit,"actual wall walk "+str(g.player.position))
	print("STEP1265 ",hz," Hz; ",triangles," triangles; 7 roof rays ",rays," max delta ",max_delta,"; old 2138 roof preserved; actual wall ray and blocked walk ",hit," failures ",errors)
	g.queue_free();await process_frame
	quit(0 if rays==7 and hit and errors.is_empty() else 1)
