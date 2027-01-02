extends RefCounted

# Only tagged surfaces of the exact 107 meshes. No glass inference at runtime.
var records=JSON.parse_string(FileAccess.get_file_as_string("res://world/landmark_glass.fm"))
var signs=[]
var last=-1.

func mesh(id,assets):
	if not records.has(id) and id!="site_adria":return assets.mesh(id)
	var parts=assets.decode(id)
	var surface=-1
	if records.has(id):
		var info=records[id]
		if FileAccess.get_sha256("res://world/"+id+".fm")!=info.sha256:return assets.upload(parts)
		surface=int(info.part)
		var arrays=parts[surface][0]
		var uv=PackedVector2Array()
		uv.resize(int(info.vertices))
		var datum=roundf(info.base*100.)*2.
		uv.fill(Vector2(0,datum))
		for k in range(0,info.tags.size(),3):
			var index=int(info.tags[k])
			uv[index]=Vector2(info.tags[k+1]/255.,datum+info.tags[k+2]/255.)
		arrays[Mesh.ARRAY_TEX_UV2]=uv
	var result=assets.upload(parts)
	if surface>=0:result.surface_set_material(surface,assets.plaster)
	# Original label() generates a separate 84-pixel-high texture per sign.
	for i in result.get_surface_count():
		var mat=result.surface_get_material(i)
		if not mat is StandardMaterial3D or not mat.albedo_texture:continue
		if mat.albedo_texture.get_height()!=84 or result.surface_get_array_index_len(i)%6!=0:continue
		var copy=mat.duplicate()
		copy.emission_enabled=true
		copy.emission_texture=mat.albedo_texture
		copy.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
		copy.emission=Color.WHITE
		copy.emission_energy_multiplier=0.
		result.surface_set_material(i,copy)
		signs.append(copy)
	return result

func dusk(night):
	if is_equal_approx(night,last):return
	last=night
	for sign_material in signs:sign_material.emission_energy_multiplier=night*.64
