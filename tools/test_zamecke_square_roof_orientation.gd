extends SceneTree
# Every selected exact existing roof, not a generic global normal flip.
# Validate actual streamed texture and visual data and original collision.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var registry=preload("res://zamecke_square_roof_orientation.gd").REGISTRY
	assert(registry.size()==14)
	var total_triangles=0;var total_vertices=0;var collision_faces=0
	for id in registry:
		var row=g.by_id[id];var spec=registry[id];var part:int=int(spec.part);var limit=float(spec.get("minAbsNormalY",.8))
		assert(await g.settle(g.location(row)));await physics_frame
		assert(g.resident.has(id) and g.model_visible(id))
		var body=g.resident[id];var inst:MeshInstance3D=body.get_child(0)
		var source=g.decode_house(row)
		var srcparts=source[0]
		if id=="BU.29274919":srcparts=preload("res://zamecke_1257_door.gd").visual_parts(srcparts)
		var ref=g.assets.upload(srcparts);var actual=inst.mesh
		assert(actual.get_surface_count()==ref.get_surface_count() and actual.get_aabb().is_equal_approx(ref.get_aabb()),id)
		for k in actual.get_surface_count():
			var a=actual.surface_get_arrays(k);var b=ref.surface_get_arrays(k)
			for key in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:assert(a[key]==b[key],id)
			if k!=part:
				for key in [Mesh.ARRAY_INDEX,Mesh.ARRAY_NORMAL]:assert(a[key]==b[key],id)
				continue
			var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var bn:PackedVector3Array=b[Mesh.ARRAY_NORMAL]
			var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var bi:PackedInt32Array=b[Mesh.ARRAY_INDEX]
			assert(v.size()==spec.vertices and ix.size()==spec.triangles*3,id)
			var triangles=0;var vertices=0;var chosen={}
			for j in range(0,ix.size(),3):
				assert(ix[j]==bi[j],id)
				if ix[j+1]==bi[j+2] and ix[j+2]==bi[j+1] and ix[j+1]!=bi[j+1]:
					triangles+=1
					for i in 3:chosen[ix[j+i]]=true
					var gn=(v[ix[j+1]]-v[ix[j]]).cross(v[ix[j+2]]-v[ix[j]]).normalized()
					assert(n[ix[j]].y>limit and n[ix[j+1]].y>limit and n[ix[j+2]].y>limit,id)
					if (v[ix[j+1]]-v[ix[j]]).cross(v[ix[j+2]]-v[ix[j]]).length_squared()>1.e-12:assert(gn.y<-limit,id)
				else:assert(ix[j+1]==bi[j+1] and ix[j+2]==bi[j+2],id)
			for i in n.size():
				if chosen.has(i):
					assert(n[i].dot(bn[i])<-.999,id);vertices+=1
				else:assert(n[i].dot(bn[i])>.999,id)
			assert(triangles==int(spec.flip) and vertices==int(spec.normalVertices),id)
			var ma:StandardMaterial3D=actual.surface_get_material(k);var mb:StandardMaterial3D=ref.surface_get_material(k)
			assert(ma.albedo_texture!=null and mb.albedo_texture!=null,id)
			var ia=ma.albedo_texture.get_image();var ib=mb.albedo_texture.get_image()
			assert(ia.get_size()==ib.get_size() and ia.get_data()==ib.get_data() and ma.roughness==mb.roughness and ma.metallic==mb.metallic and ma.cull_mode==mb.cull_mode,id)
			total_triangles+=triangles;total_vertices+=vertices
		var collider:CollisionShape3D=null
		for child in body.get_children():
			if child is CollisionShape3D:collider=child;break
		assert(collider!=null and collider.shape is ConcavePolygonShape3D,id)
		var faces=collider.shape.get_faces()
		assert(faces==source[1],id+" original exact collision triangles")
		collision_faces+=faces.size()/3
		print("PASS ROOF ",id," ",spec.flip," reversed triangles ",spec.normalVertices," source normals; original collision triangles ",faces.size()/3," actual ",hz," Hz")
	assert(total_triangles==16385 and total_vertices==48905)
	print("PASS 14 square roofs; ",total_triangles," triangles ",total_vertices," normals, ",collision_faces," original collision faces unchanged, ",hz," Hz")
	g.queue_free();await process_frame;quit()
