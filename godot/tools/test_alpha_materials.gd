extends SceneTree
# Confirm actual ArrayMesh materials, not merely metadata on disk.
func _init():
	var lib=preload("res://assets.gd").new()
	var expected=JSON.parse_string(FileAccess.get_file_as_string("res://world/material_alpha.fm"))
	assert(expected.schema==1 and expected.counts.validatedModels==886)
	var counts={}
	var surfaces=0
	var textured=0
	for id in expected.models:
		var mesh=lib.mesh(id)
		for index in expected.models[id]:
			var data=expected.models[id][index]
			var mat=mesh.surface_get_material(int(index))
			assert(mat is StandardMaterial3D,id)
			assert((mat.albedo_texture!=null)==bool(data.textured),id)
			assert(absf(mat.albedo_color.a-float(data.opacity))<.00001,id)
			var mode:int=mat.transparency
			match data.mode:
				"BLEND":assert(mode==BaseMaterial3D.TRANSPARENCY_ALPHA,id)
				"MASK":
					assert(mode==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR,id)
					assert(absf(mat.alpha_scissor_threshold-float(data.cutoff))<.00001,id)
				"OPAQUE":assert(mode==BaseMaterial3D.TRANSPARENCY_DISABLED,id)
				_:assert(false,id)
			counts[data.mode]=counts.get(data.mode,0)+1
			surfaces+=1
			if data.textured:textured+=1
	# Explicit alpha surfaces must not affect shared material used by opaque ones.
	assert(lib.solid.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED)
	assert(lib.solid.albedo_color.a==1.)
	for mode in counts:assert(counts[mode]==int(expected.counts[mode]))
	assert(surfaces>0 and expected.models.size()==expected.counts.explicitModels)
	print("PASS alpha model materials ",expected.models.size()," models ",surfaces," surfaces (",textured," textured), ",counts)
	quit()
