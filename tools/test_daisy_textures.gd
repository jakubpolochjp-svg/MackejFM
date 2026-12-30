extends SceneTree
# Exact ID/hash links were compared to the public source index and HTML
# stream registry by the offline audit. Check packed Godot data/materials.
func _init():
	var lib=preload("res://assets.gd").new()
	var expected=JSON.parse_string(FileAccess.get_file_as_string("res://tools/daisy_texture_audit.json"))
	var rows={}
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")):rows[row[0]]=row
	var models=0
	var textured_models=0
	var textured_surfaces=0
	var solid_surfaces=0
	var explicit_alpha=0
	var explicit_pbr=0
	var texture_keys={}
	var faces=0
	var lod_surfaces=0
	var roughness={}
	var metallic={}
	for entry in expected.exact:
		var id:String=entry.mapId
		assert(rows.has(id) and rows[id][6]==entry.modelId and rows[id][5]==entry.nearTriangles,id)
		var parts=lib.decode(id)
		var mesh=lib.upload(parts)
		assert(mesh.get_surface_count()==parts.size())
		var count=0
		var textured=false
		for i in parts.size():
			var part=parts[i]
			var arrays:Array=part[0]
			count+=arrays[Mesh.ARRAY_INDEX].size()/3
			for lod:PackedInt32Array in part[1].values():
				assert(not lod.is_empty(),id)
				lod_surfaces+=1
			var mat=mesh.surface_get_material(i)
			if mat is StandardMaterial3D and mat.albedo_texture!=null:
				assert(mat.albedo_texture.get_width()<=384 and mat.albedo_texture.get_height()<=384,id)
				var uvs:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
				assert(uvs.size()==arrays[Mesh.ARRAY_VERTEX].size(),id)
				for uv in uvs:assert(uv.is_finite(),id)
				if part[2] is Array:
					var img:Image=part[2][1]
					assert(not img.is_empty(),id)
					assert(img.has_mipmaps() or (img.get_width()==1 and img.get_height()==1),id)
					assert(mat.albedo_texture.get_width()==img.get_width(),id)
					texture_keys[part[2][0]]=true
				textured_surfaces+=1
				textured=true
			else:
				solid_surfaces+=1
			if not part[4].is_empty():
				explicit_pbr+=1
				assert(mat is StandardMaterial3D,id)
				assert(absf(mat.roughness-float(part[4].roughness))<.00001,id)
				assert(absf(mat.metallic-float(part[4].metallic))<.00001,id)
				assert(mat.albedo_texture==null,id)

			if mat is StandardMaterial3D:
				roughness[mat.roughness]=true
				metallic[mat.metallic]=true
			if not part[3].is_empty():
				explicit_alpha+=1
				assert(mat is StandardMaterial3D,id)
				assert(absf(mat.albedo_color.a-float(part[3].opacity))<.00001,id)
		assert(count==entry.nearTriangles,id)
		faces+=count
		models+=1
		if textured:textured_models+=1
	assert(models==154 and textured_models==154 and textured_surfaces==1716 and explicit_pbr==145)
	print("PASS DAISY exact models ",models," textured ",textured_models," textured surfaces ",textured_surfaces," solid/colour ",solid_surfaces," unique texture keys ",texture_keys.size()," explicit alpha surfaces ",explicit_alpha," restored source PBR ",explicit_pbr," LOD surfaces ",lod_surfaces," near triangles ",faces)
	print("Runtime StandardMaterial roughness ",roughness.keys()," metallic ",metallic.keys()," (not proof of original GLB PBR)")
	quit()
