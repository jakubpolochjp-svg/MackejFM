extends SceneTree
func _init():call_deferred("run")
func digest(data):
	var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(data);return ctx.finish().hex_encode()
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/daisy_import_outer_qa.json"));var focus=Vector3.ZERO
	for m in qa.models:focus+=Vector3(m.pivot[0],0,m.pivot[2])
	focus/=qa.models.size()
	assert(await g.settle(focus));await physics_frame
	var textures=0;var faces=0;var roof_count=0;var wall_count=0;var physical_walls=0
	for model in qa.models:
		var id=model.mapId;assert(g.resident.has(id) and g.resident[id].visible and g.model_visible(id))
		assert(g.replacement_mask.get_pixel(int(model.slot),0).r>.5)
		assert(digest(FileAccess.get_file_as_bytes("res://world/"+id+".fm"))==model.packedSHA256)
		var body=g.resident[id];assert(body.position.distance_to(Vector3(model.pivot[0],model.pivot[1],model.pivot[2]))<.001)
		assert(body.get_child_count()==1,"Stable proxy should own actual collision")
		var mesh=body.get_child(0).mesh;assert(mesh.get_surface_count()==int(model.surfaces))
		var ntex=0;var ntri=0
		for i in mesh.get_surface_count():
			var mat=mesh.surface_get_material(i);assert(mat is StandardMaterial3D)
			if mat.albedo_texture!=null:
				ntex+=1;assert(mat.albedo_texture.get_width()<=384 and mat.albedo_texture.get_height()<=384)
				assert(absf(mat.roughness-.84)<.00001)
			else:assert(absf(mat.roughness-.32)<.00001)
			assert(absf(mat.metallic)<.00001)
			ntri+=mesh.surface_get_array_index_len(i)/3
		assert(ntex==int(model.texturedSurfaces) and ntri==int(model.triangles));textures+=ntex;faces+=ntri
		var q=model.roofProbeXZ;var p=Vector3(q[0],body.position.y,q[1]);var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*65,p-Vector3.UP*3,1,[g.car.get_rid(),g.player.get_rid()]);var roof=g.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not roof.is_empty() and absf(roof.position.y-p.y-float(model.fallbackHeightM))<4.,id+" roof collision")
		roof_count+=1
		var start=model.wallProbeXZ[0];var end=model.wallProbeXZ[1];var v=Vector3(start[0],p.y+3.,start[1]);var dest=Vector3(end[0],p.y+3.,end[1]);ray=PhysicsRayQueryParameters3D.create(v,dest,1,[g.car.get_rid(),g.player.get_rid()]);var wall=g.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not wall.is_empty() and absf(wall.normal.y)<.2,id+" side collision")
		wall_count+=1
	# Physical controller tests require real local terrain collision streaming,
	# not just the more distant visual-house focus used above.
	for model in qa.models:
		var id=model.mapId;var start=model.wallProbeXZ[0];var end=model.wallProbeXZ[1]
		var player=g.player;var start3=Vector3(start[0],0,start[1]);var dir=Vector3(end[0]-start[0],0,end[1]-start[1]).normalized()
		g.prioritize(start3);await physics_frame
		g.driving=false;player.visible=true;player.collision_layer=1;player.collision_mask=3;player.position=g.on_floor(start3);player.velocity=Vector3.ZERO;g.heading=atan2(-dir.x,-dir.z)
		player.test_move(player.transform,Vector3.DOWN*.45)
		var hit_wall=false
		for step in int(hz*2.5):
			await physics_frame
			g.stream(player.position);g.motion(1./hz,1.,0.,false,false)
			for k in player.get_slide_collision_count():
				var collision=player.get_slide_collision(k)
				if absf(collision.get_normal().y)<.69:hit_wall=true
			if hit_wall:break
		if not hit_wall:print("WALK_DIAG ",id," start ",start3," end ",player.position," dir ",dir," floor ",player.is_on_floor())
		assert(hit_wall,id+" walking contact")
		physical_walls+=1
	assert(await g.settle(focus))
	# Whole review group visible -> temporarily absent half hides all. in -> both visible; manually remove one resident to simulate one
	# side arriving later, without changing the persistent source registry.
	for group in qa.groups:
		var key=group[-1];var removed=g.resident[key];g.resident.erase(key);g.refresh_pair_visibility(key)
		for id in group:
			assert(not g.model_visible(id) and g.replacement_mask.get_pixel(int(g.by_id[id][7]),0).r<.5)
			if g.resident.has(id):assert(not g.resident[id].visible)
		g.resident[key]=removed;g.refresh_pair_visibility(key)
		for id in group:assert(g.model_visible(id) and g.resident[id].visible)
	assert(await g.settle(Vector3.ZERO))
	for model in qa.models:assert(not g.resident.has(model.mapId) and g.replacement_mask.get_pixel(int(model.slot),0).r<.5)
	assert(await g.settle(focus))
	for model in qa.models:assert(g.model_visible(model.mapId))
	print("PASS Daisy outer Novodvorská models ",qa.models.size(),", textured surfaces ",textures,", faces ",faces,", roof rays ",roof_count,", wall rays ",wall_count,", actual blocked walks ",physical_walls,", atomic fallback groups ",qa.groups.size(),", reload, rate ",hz)
	g.queue_free();await process_frame;quit()
