extends RefCounted

var faces:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://world/wall_faces.fm"))

func attach(id:String,facade:MeshInstance3D,parts:Array,plaster:Material):
	if not faces.has(id):return
	var points:=PackedVector3Array()
	var indices:=PackedInt32Array()
	for key in faces[id]:
		var part:=int(key)
		if part>=parts.size():continue
		var material=facade.mesh.surface_get_material(part)
		if material!=plaster:
			if not material is StandardMaterial3D:continue
			if material.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED or material.cull_mode!=BaseMaterial3D.CULL_DISABLED:continue
		var entry=parts[part]
		var pos:PackedVector3Array=entry[0][Mesh.ARRAY_VERTEX]
		var ix:PackedInt32Array=entry[1].get(.12,entry[0][Mesh.ARRAY_INDEX])
		for offset in faces[id][key]:
			var i:=int(offset)
			if i+2>=ix.size():continue
			var a:=pos[ix[i]]
			var b:=pos[ix[i+1]]
			var c:=pos[ix[i+2]]
			for v:Vector3 in [a,b,c]:
				indices.append(points.size())
				points.append(v)
	if points.is_empty():return
	var occluder:=ArrayOccluder3D.new()
	occluder.set_arrays(points,indices)
	var wall:=OccluderInstance3D.new()
	wall.occluder=occluder
	facade.add_child(wall)
