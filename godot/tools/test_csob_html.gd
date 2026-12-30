extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/html_csob_meta.fm"))
	var faces=0;var actual_textures=0;var alpha=0
	for obj in data.objects:
		assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+obj.id+".fm"))=="inline:"+obj.sha256)
		var node=g.get_node(obj.id);var mesh=node.mesh
		g.prioritize(node.position);await physics_frame
		assert(mesh.get_surface_count()==obj.materials.size())
		for i in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(i);var m=mesh.surface_get_material(i);var p=obj.materials[i]
			assert(a[Mesh.ARRAY_INDEX].size()/3==int(p.faces) and a[Mesh.ARRAY_VERTEX].size()==int(p.vertices))
			assert((m.albedo_texture!=null)==p.textured)
			if p.textured:actual_textures+=1
			if p.transparent:alpha+=1;assert(m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA)
			faces+=int(p.faces)
	# Public façade signage planes from exact original capture. The existing
	# block must not obscure the source signs along their outward normals.
	var rows=[[[517.38247,-10.28780,214.74420],[-.943796,0,-.330528]],[[519.26637,-10.28780,225.83649],[-.935945,0,.352146]],[[530.32667,-10.28780,203.35470],[-.578147,0,-.815933]],[[519.72952,-12.88780,222.75105],[-.935945,0,.352146]],[[-599.28846,-26.60597,1055.55769],[-.923077,0,.384615]],[[-595.07454,-26.60597,1063.43360],[-.830296,0,.557322]]]
	for row in rows:
		var t=Vector3(row[0][0],row[0][1],row[0][2]);var n=Vector3(row[1][0],row[1][1],row[1][2])
		g.prioritize(t);await physics_frame
		var ray=PhysicsRayQueryParameters3D.create(t+n*2.5,t+n*.025,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		print("SIGN ",t," occlusion ",hit)
		assert(hit.is_empty(),"existing collision obscures source exterior "+str(t))
	assert(faces==984 and actual_textures==3 and alpha==1)
	print("PASS two exact original facade overlays, 984 faces, all six source signage planes not blocked by existing collision")
	g.queue_free();await process_frame;quit()
