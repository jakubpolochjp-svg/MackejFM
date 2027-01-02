extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	var counts=[]
	for point in [Vector3.ZERO,Vector3(-465,0,1150),Vector3.ZERO]:
		assert(await g.settle(point))
		await process_frame
		var walls=0
		var triangles=0
		g.quality(true)
		for id in g.resident:
			var facade=g.resident[id].get_child(0)
			assert(is_equal_approx(facade.lod_bias,1. if id=="BU.29274925" else .65))
			var casters=facade.find_children("*","OccluderInstance3D",false,false)
			assert(casters.size()<=1)
			if casters.is_empty():continue
			var oc=casters[0]
			assert(oc.transform==Transform3D.IDENTITY and oc.is_visible_in_tree()==facade.is_visible_in_tree())
			var pts=oc.occluder.vertices
			assert(pts.size()<=144 and pts.size()%3==0)
			# Check triangles against actual submitted high-detail surfaces.
			var expected={}
			for i in range(0,pts.size(),3):expected[[pts[i],pts[i+1],pts[i+2]]]=true
			for i in facade.mesh.get_surface_count():
				var mat=facade.mesh.surface_get_material(i)
				if mat!=g.assets.plaster and (not mat is StandardMaterial3D or mat.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or mat.cull_mode!=BaseMaterial3D.CULL_DISABLED):continue
				var a=facade.mesh.surface_get_arrays(i)
				var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
				var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
				for j in range(0,ix.size(),3):
					expected.erase([v[ix[j]],v[ix[j+1]],v[ix[j+2]]])
					if expected.is_empty():break
				if expected.is_empty():break
			assert(expected.is_empty(),id)
			walls+=1
			triangles+=pts.size()/3
		assert(walls>10 and triangles>100)
		g.quality(false)
		for body in g.resident.values():assert(body.get_child(0).lod_bias==1.)
		counts.append([walls,triangles])
		print("OCCLUSION ",point," ",counts.back())
	assert(counts[0]==counts[2])
	print("PASS opaque wall coverage, LOD switch and reload")
	g.queue_free()
	await process_frame
	quit()
