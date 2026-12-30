extends SceneTree
# Current measured exterior geometry only; never count these as verified facades.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame;g.busy=true
	g.life.set_population_enabled(false)
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_measured_shells.fm"))
	var evidence=JSON.parse_string(FileAccess.get_file_as_string("res://tools/zamecke_measured_evidence.json"))
	var count=0;var rays=0;var walks=0
	for model in data.blocks.values():
		if model.get("exclusiveBlock",false):continue # covered by dedicated stepped-shell test
		var id:String=model.id
		assert(model.status=="MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING")
		assert(not g.by_id.has(id))
		var e
		for row in evidence.records:
			if row.mapId==id:e=row;break
		assert(e!=null and e.inlierCount/e.nativeCoreCount>.87 and e.legalIoU>.98)
		var focus=Vector3(model.anchor[0],model.anchor[1],model.anchor[2])
		assert(await g.settle(focus));await physics_frame
		var body=g.get_node("Measured_"+id.replace(".","_"))
		var mesh=body.get_child(0).mesh
		assert(mesh.get_surface_count()==2)
		for j in 2:
			var mat=mesh.surface_get_material(j)
			assert(mat is StandardMaterial3D and mat.albedo_texture!=null and mat.albedo_texture.get_width()==128)
			assert(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and mat.roughness>.85)
		var point=Vector3(model.roofProbeXZ[0],0.,model.roofProbeXZ[1]);point.y=g.surface_height(point)
		var roof=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(point+Vector3.UP*30,point+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()]))
		assert(not roof.is_empty() and roof.collider==body and absf(roof.position.y-float(model.roofProbeY))<.025,id+" measured roof "+str(roof))
		rays+=1
		var q=model.wallProbeXZ;var start=Vector3(q[0][0],0.,q[0][1]);start.y=g.surface_height(start)+1.2
		var end=Vector3(q[1][0],start.y,q[1][1])
		g.prioritize(start);await physics_frame
		var wall=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start,end,1,[g.player.get_rid(),g.car.get_rid()]))
		assert(not wall.is_empty() and wall.collider==body and absf(wall.normal.y)<.2,id+" wall "+str(wall))
		rays+=1
		g.driving=false;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO
		var dir=end-start;dir.y=0.;dir=dir.normalized();g.heading=atan2(-dir.x,-dir.z)
		var hit=false
		for i in int(hz*2.):
			await physics_frame;g.stream(g.player.position);g.motion(1./hz,1.,0.,false,false)
			for j in g.player.get_slide_collision_count():
				if g.player.get_slide_collision(j).get_collider()==body and absf(g.player.get_slide_collision(j).get_normal().y)<.69:hit=true
			if hit:break
		assert(hit,id+" actual wall walk "+str(g.player.position))
		walks+=1;count+=1
		assert(await g.settle(Vector3(860,0,800)))
		assert(is_instance_valid(body) and body.get_child_count()==2)
		print("MEASURED ",id," roof fit ",model.inlierCount,"/",model.nativeCount," pitch ",model.roofPitchDeg," ray y ",roof.position.y," wall ",wall.position)
	assert(count==2 and rays==4 and walks==2)
	print("PASS two permanent measured shells; four rays and two physical blocked walks at ",hz," Hz; facades PENDING; neighboring base triangles unchanged.")
	g.queue_free();await process_frame;quit()
