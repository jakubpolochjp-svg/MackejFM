extends SceneTree
# Audit actual decoded data (not mere file existence) without claiming GPU rendering.
func _init():
	var lib=preload("res://assets.gd").new()
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://world/houses.fm"))
	rows.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")))
	var ids={}
	var texture_keys={}
	var textured_models=0
	var textured_surfaces=0
	var procedural_surfaces=0
	var lod_surfaces=0
	var surfaces=0
	var triangles=0
	for row in rows:
		var id:String=row[0]
		assert(not ids.has(id),id)
		ids[id]=true
		var parts=lib.decode(id)
		var textured=false
		var faces=0
		for part in parts:
			surfaces+=1
			var arrays:Array=part[0]
			var verts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			assert(not verts.is_empty() and not ix.is_empty() and ix.size()%3==0,id)
			var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
			assert(normals.size()==verts.size(),id)
			assert(arrays[Mesh.ARRAY_COLOR].size()==verts.size(),id)
			for index in ix:assert(index>=0 and index<verts.size(),id)
			for v in verts:assert(v.is_finite(),id)
			faces+=ix.size()/3
			for lod:PackedInt32Array in part[1].values():
				assert(not lod.is_empty() and lod.size()%3==0 and lod.size()<=ix.size(),id)
				for index in lod:assert(index>=0 and index<verts.size(),id)
				lod_surfaces+=1
			var mat=part[2]
			if mat is Array:
				var img:Image=mat[1]
				assert(not img.is_empty() and img.get_width()>0 and img.get_height()>0,id)
				assert(img.has_mipmaps() or (img.get_width()==1 and img.get_height()==1),id)
				assert(arrays[Mesh.ARRAY_TEX_UV] is PackedVector2Array and arrays[Mesh.ARRAY_TEX_UV].size()==verts.size(),id)
				texture_keys[mat[0]]=true
				textured_surfaces+=1
				textured=true
			else:
				assert(mat==lib.plaster or mat==lib.solid,id)
				procedural_surfaces+=1
		assert(faces==int(row[5]),id)
		triangles+=faces
		if textured:textured_models+=1
	assert(ids.size()==1217 and textured_models>0 and lod_surfaces>0)
	print("PASS MODEL_MATERIALS models=",ids.size()," textured_models=",textured_models," surfaces=",surfaces," textured_surfaces=",textured_surfaces," procedural_or_color=",procedural_surfaces," unique_maps=",texture_keys.size()," lod_surfaces=",lod_surfaces," triangles=",triangles)
	quit()
