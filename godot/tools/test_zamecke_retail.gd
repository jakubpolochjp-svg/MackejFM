extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame;g.busy=true
	g.life.set_population_enabled(false)
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/zamecke_retail_qa.json"))
	var textures=0;var faces=0;var alpha=0;var rays=0;var walks=0
	for model in data.objects:
		var id:String=model.id
		var focus=Vector3(model.anchor[0],model.anchor[1],model.anchor[2])
		assert(await g.settle(focus));await physics_frame
		assert(g.resident.has(id) and g.model_visible(id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5,id)
		assert(FileAccess.get_sha256("res://world/"+id+".fm")==model.packedSHA256,id)
		var body=g.resident[id];assert(body.get_child_count()==1)
		var mesh=body.get_child(0).mesh;assert(mesh.get_surface_count()==model.materials.size())
		for i in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(i);var m=mesh.surface_get_material(i);var q=model.materials[i]
			assert(m is StandardMaterial3D and a[Mesh.ARRAY_INDEX].size()/3==int(q.faces) and a[Mesh.ARRAY_VERTEX].size()==int(q.vertices))
			assert(absf(m.roughness-q.roughness)<.002 and absf(m.metallic-q.metallic)<.002)
			assert(m.albedo_texture!=null)
			if q.transparent:
				assert(m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA)
				alpha+=1
			textures+=1;faces+=int(q.faces)
		var point=Vector3(model.roofProbeXZ[0],0.,model.roofProbeXZ[1]);point.y=g.surface_height(point)
		var roof=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(point+Vector3.UP*50,point+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()]))
		assert(not roof.is_empty() and absf(roof.position.y-float(model.collision.roofY))<.025,id+" exact source roof")
		var roof_shape=roof.collider.shape_owner_get_owner(roof.collider.shape_find_owner(roof.shape))
		assert(roof_shape.name=="Source_"+id.replace(".","_"),id+" source roof collision shape")
		var q=model.wallProbeXZ;var start=Vector3(q[0][0],0.,q[0][1]);start.y=g.surface_height(start)+1.2
		var end=Vector3(q[1][0],start.y,q[1][1])
		g.prioritize(start);await physics_frame
		var wall=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start,end,1,[g.player.get_rid(),g.car.get_rid()]))
		assert(not wall.is_empty() and absf(wall.normal.y)<.2,id+" wall")
		var wall_shape=wall.collider.shape_owner_get_owner(wall.collider.shape_find_owner(wall.shape))
		assert(wall_shape.name=="Source_"+id.replace(".","_"),id+" source wall collision shape")
		rays+=2
		g.driving=false;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO
		var dir=end-start;dir.y=0.;dir=dir.normalized();g.heading=atan2(-dir.x,-dir.z)
		var hit=false
		for i in int(hz*2.):
			await physics_frame;g.stream(g.player.position);g.motion(1./hz,1.,0.,false,false)
			for j in g.player.get_slide_collision_count():
				if g.player.get_slide_collision(j).get_collider()==wall.collider and absf(g.player.get_slide_collision(j).get_normal().y)<.69:hit=true
			if hit:break
		assert(hit,id+" actual wall walk "+str(g.player.position))
		walks+=1
		print("RETAIL ",id," faces ",model.faces," slot ",model.slot," roof ",roof.position.y," source anchor ",model.anchor[1]," contact ",wall.position)
		assert(await g.settle(Vector3(860,0,800)))
		assert(not g.resident.has(id) and g.replacement_mask.get_pixel(int(model.slot),0).r<.5,id+" unload")
		assert(await g.settle(focus))
		assert(g.model_visible(id) and g.replacement_mask.get_pixel(int(model.slot),0).r>.5,id+" reload")
	assert(faces==2019 and textures==30 and alpha==1 and rays==4 and walks==2)
	print("PASS original Zamecke retail: 2 models, ",faces," faces, ",textures," original textures and alpha, 4 collision probes, 2 blocked walks, unload/reload at ",hz," Hz")
	g.queue_free();await process_frame;quit()
