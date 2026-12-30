extends SceneTree
func _init():call_deferred("run")
func run():
	var lib=preload("res://assets.gd").new();var audit=JSON.parse_string(FileAccess.get_file_as_string("res://tools/legacy_facade_audit.json"));var count=0;var total=0
	assert(lib.legacy_facades.size()==31 and audit.held.is_empty())
	for model in audit.matched:
		var id:String=model.mapId;var parts=lib.decode(id);var mesh=lib.upload(parts);var tags=0;var verts=0
		var metadata=JSON.parse_string(FileAccess.get_file_as_string("res://world/"+lib.legacy_facades[id].path))
		for i in parts.size():
			var a=mesh.surface_get_arrays(i);var uv2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2];var colors:PackedColorArray=a[Mesh.ARRAY_COLOR]
			var source=metadata[i];var data=Marshalls.base64_to_raw(source.payload).decompress(int(source.packedSize),FileAccess.COMPRESSION_DEFLATE)
			assert(uv2.size()==colors.size() and data.size()==colors.size()*5)
			for k in colors.size():
				assert(absf(colors[k].r-float(data[k*5])/255.)<.004 and absf(uv2[k].x-float(data[k*5+3])/255.)<.001)
				if uv2[k].x>.001:tags+=1
			verts+=colors.size()
		assert(tags==int(model.taggedRuntimeVertices) and verts==int(model.runtimeVertices),id)
		count+=tags;total+=verts
	assert(total==1038988 and count==6728)
	var shader=lib.plaster.shader.code;assert(not shader.contains("floor(world_pos") and shader.contains("pane_seed=UV2.x"))
	print("PASS original HTML square AO/color and exact source glass tags on 31 models, vertices ",total,", actual glass vertices ",count,", no world-grid pane guess")
	quit()
