extends RefCounted

var catalog:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://world/bridge_sections.fm"))

func install(game,id:String,parent:Node3D,material:Material=null):
	var path="res://world/"+id
	var record=catalog.get(id)
	# Fall back to the original visual after asset edits until repacked.
	if record==null or FileAccess.get_sha256(path+".fm")!=record.source or not FileAccess.file_exists(path+"_sections.fm") or FileAccess.get_sha256(path+"_sections.fm")!=record.output:
		var original=game.display_mesh(id,parent,Vector3.ZERO)
		original.material_override=material
		return
	var group=Node3D.new()
	group.name=id
	parent.add_child(group)
	var parts=game.assets.decode(id+"_sections")
	assert(parts.size()==int(record.sections))
	for part in parts:
		var piece=MeshInstance3D.new()
		piece.mesh=game.assets.upload([part])
		piece.material_override=material
		group.add_child(piece)
