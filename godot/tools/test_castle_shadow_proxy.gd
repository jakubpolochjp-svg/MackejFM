extends SceneTree
# Original visual arrays/material textures/collision invariant and actual
# streamed lifecycle. Only local shadow caster is replaced.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var id="BU.29274925";var row=g.by_id[id];var original=g.decode_house(row)
	assert(await g.settle(g.location(row)));await physics_frame
	assert(g.resident.has(id) and g.model_visible(id))
	var body=g.resident[id];var inst:MeshInstance3D=body.get_child(0);var reference=g.assets.upload(original[0]);var actual=inst.mesh
	assert(actual.get_surface_count()==reference.get_surface_count() and actual.get_aabb().is_equal_approx(reference.get_aabb()))
	var total_triangles=0
	for k in actual.get_surface_count():
		var a=actual.surface_get_arrays(k);var b=reference.surface_get_arrays(k)
		for key in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_INDEX]:assert(a[key]==b[key],str(k)+" source")
		total_triangles+=a[Mesh.ARRAY_INDEX].size()/3
		var ma=actual.surface_get_material(k);var mb=reference.surface_get_material(k)
		assert(ma.get_class()==mb.get_class())
		if mb is StandardMaterial3D:
			assert(ma.roughness==mb.roughness and ma.metallic==mb.metallic and ma.cull_mode==mb.cull_mode)
			if mb.albedo_texture!=null:
				assert(ma.albedo_texture!=null and ma.albedo_texture.get_image().get_data()==mb.albedo_texture.get_image().get_data())
		elif mb is ShaderMaterial:
			assert(ma.shader==mb.shader)
	var collider:CollisionShape3D=null
	var count=0
	for child in body.get_children():
		if child is CollisionShape3D:collider=child;count+=1
	assert(collider!=null and count==1 and collider.shape is ConcavePolygonShape3D)
	assert(collider.shape.get_faces()==original[1])
	var proxy:MeshInstance3D=body.get_node("CastleClosedShadowProxy")
	assert(proxy.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY and inst.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	assert(proxy.transform==Transform3D.IDENTITY and proxy.get_child_count()==0 and proxy.visible)
	var shadow_mesh=proxy.mesh
	assert(shadow_mesh.surface_get_array_index_len(0)==int(g.castle_shadow_spec.triangleCount)*3)
	var far=Vector3(790,0.,810)
	g.prioritize(far);await physics_frame;await process_frame
	assert(not g.resident.has(id))
	assert(await g.settle(g.location(row)));await physics_frame
	assert(g.resident.has(id) and g.model_visible(id))
	var again=g.resident[id];var p2:MeshInstance3D=again.get_node("CastleClosedShadowProxy")
	assert(p2.mesh==shadow_mesh and again.get_child(0).cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	assert(p2.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
	var proxies=0
	for child in again.get_children():
		if child.name=="CastleClosedShadowProxy":proxies+=1
	assert(proxies==1)
	print("CASTLE SHADOW PROXY PASS ",hz," Hz visible triangles ",total_triangles," original collision faces ",original[1].size()/3," shadow only triangles ",g.castle_shadow_spec.triangleCount," unload/reload exact, one proxy")
	g.queue_free();await process_frame;quit()
