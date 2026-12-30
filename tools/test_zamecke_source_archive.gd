extends SceneTree
# Confirm actual decoded game assets match user's source archive audit.
func _init():
	var lib=preload("res://assets.gd").new()
	var qa=JSON.parse_string(FileAccess.get_file_as_string("res://tools/zamecke_source_archive_qa.json"))
	var total=0;var textures=0;var textured_faces=0
	for model in qa.objects:
		var mesh=lib.mesh(model.id)
		var count=0
		for i in mesh.get_surface_count():
			count+=mesh.surface_get_array_index_len(i)/3
		assert(count==int(model.sourceTriangles),model.id)
		for src in model.surfaces:
			var i=int(src.index)
			var mat=mesh.surface_get_material(i)
			assert(mat is StandardMaterial3D and mat.albedo_texture!=null,model.id)
			assert(absf(mat.roughness-float(src.roughness))<.00001 and absf(mat.metallic-float(src.metallic))<.00001,model.id)
			var tris=mesh.surface_get_array_index_len(i)/3
			assert(tris==int(src.faces),model.id)
			textured_faces+=tris
			textures+=1
		total+=1
	assert(total==113 and textures==61 and textured_faces==69974)
	print("PASS original archive 113 exact model triangles, 61 raw texture surfaces, 69974 textured triangles, restored PBR")
	quit()
