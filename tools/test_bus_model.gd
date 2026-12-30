extends SceneTree
# Source-based bus asset validation; no claim of active MHD or visual render.
func _init():call_deferred("run")
func run():
	var results=[];var trace=[]
	for detail in [true,false]:
		var bus=load("res://bus_model.gd").new();root.add_child(bus)
		assert(bus.initialize("309",Color("3a9a46"),"Poliklinika",detail))
		var mesh=bus.mesh.mesh;var triangles=0;var surfaces=[]
		for i in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(i);var vb:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			assert(not vb.is_empty())
			for p in vb:assert(p.is_finite())
			if ix.is_empty():triangles+=vb.size()/3
			else:
				for j in ix:assert(j>=0 and j<vb.size())
				triangles+=ix.size()/3
			if OS.get_environment("BUS_MODEL_TRACE")!="":
				var points=[];var ids=[]
				for p in vb:points.append([p.x,p.y,p.z])
				for j in ix:ids.append(j)
				var m=mesh.surface_get_material(i)
				surfaces.append({"points":points,"indices":ids,"color":[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b,m.albedo_color.a],"roughness":m.roughness})
		var size=mesh.get_aabb().size
		assert(size.x>2.55 and size.x<2.8 and size.y>2.8 and size.y<3.2 and size.z>12. and size.z<12.3)
		assert(mesh.get_surface_count()<=12 and bus.signs.size()==(3 if detail else 2))
		assert(bus.materials.glass.transparency==(BaseMaterial3D.TRANSPARENCY_ALPHA if detail else BaseMaterial3D.TRANSPARENCY_DISABLED))
		var moving_triangles=0;var moving_surfaces=0
		if detail:
			assert(bus.door_animation.leaves.size()==6)
			for leaf in bus.door_animation.leaves:
				var leaf_mesh=leaf.node.mesh;moving_surfaces+=leaf_mesh.get_surface_count()
				for i in leaf_mesh.get_surface_count():
					var a=leaf_mesh.surface_get_arrays(i);var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
					moving_triangles+=a[Mesh.ARRAY_VERTEX].size()/3 if ix.is_empty() else ix.size()/3
		results.append({"detail":detail,"size":size,"surfaces":mesh.get_surface_count()+moving_surfaces,"triangles":triangles+moving_triangles,"movingDoorTriangles":moving_triangles})
		trace.append({"detail":detail,"triangles":triangles,"surfaces":surfaces})
		bus.queue_free();await process_frame
	assert(results[0].triangles==2592 and results[1].triangles==1116 and results[0].movingDoorTriangles==432 and results[1].movingDoorTriangles==0)
	if OS.get_environment("BUS_MODEL_TRACE")!="":
		var f=FileAccess.open(OS.get_environment("BUS_MODEL_TRACE"),FileAccess.WRITE);f.store_string(JSON.stringify(trace));f.close()
	print("PASS archived project bus model near/far ",results)
	quit()
