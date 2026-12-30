extends RefCounted

var textures := {}
var grid=PackedInt32Array()
var detail=JSON.parse_string(FileAccess.get_file_as_string("res://world/detail.fm"))
var owners={}
var surface_alpha={}
var surface_pbr={}
var map_index=JSON.parse_string(FileAccess.get_file_as_string("res://world/map_index.fm"))
var maps=FileAccess.open("res://world/maps.fm",FileAccess.READ)
var saved_faces=0
var plaster := ShaderMaterial.new()
var solid := StandardMaterial3D.new()

func _init():
	# Generated only from explicit source extraMaterials, not guessed from color.
	if FileAccess.file_exists("res://world/material_alpha.fm"):
		var alpha_data=JSON.parse_string(FileAccess.get_file_as_string("res://world/material_alpha.fm"))
		assert(alpha_data.schema==1)
		surface_alpha=alpha_data.models
	if FileAccess.file_exists("res://world/material_pbr.fm"):
		var pbr_data=JSON.parse_string(FileAccess.get_file_as_string("res://world/material_pbr.fm"))
		assert(pbr_data.schema==1)
		surface_pbr=pbr_data.models
	detail.merge(JSON.parse_string(FileAccess.get_file_as_string("res://world/new_lod.fm")))
	for prefix in ["block","suburb"]:
		owners.merge(JSON.parse_string(FileAccess.get_file_as_string("res://world/"+prefix+"_owners.fm")))
	plaster.shader=preload("res://facade.gdshader")
	solid.vertex_color_use_as_albedo = true
	solid.vertex_color_is_srgb = true
	solid.cull_mode = BaseMaterial3D.CULL_DISABLED
	solid.roughness = 0.84

func material(data: PackedByteArray):
	return upload_material(decode_material(data))

func decode_material(data: PackedByteArray):
	if data.is_empty():
		return solid
	var shared=data.size()==25 and data[0]==64
	var key=data.slice(1).get_string_from_ascii() if shared else hash(data)
	if textures.has(key):
		var cached=textures[key].get_ref()
		if cached!=null:return cached
	if textures.size()>=96:
		for id in textures.keys():
			if textures[id].get_ref()==null:textures.erase(id)

	if shared:
		var part=map_index[key]
		maps.seek(int(part[0]))
		data=maps.get_buffer(int(part[1]))
	var image = Image.new()
	var result = image.load_png_from_buffer(data) if data[0]==137 else image.load_jpg_from_buffer(data)
	assert(result==OK)
	image.generate_mipmaps()
	return [key,image]

func upload_material(source):
	if not source is Array:return source
	var key=source[0]
	if textures.has(key):
		var cached=textures[key].get_ref()
		if cached!=null:return cached
	var image=source[1]
	var mat = solid.duplicate()
	mat.albedo_texture = ImageTexture.create_from_image(image)
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if image.detect_alpha()!=Image.ALPHA_NONE:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	textures[key]=weakref(mat)
	return mat

func apply_alpha(material:Material,props:Dictionary) -> Material:
	if props.is_empty():return material
	# Never change a shared texture/solid material in place. A single image can
	# be used by both opaque and transparent surfaces.
	assert(material is StandardMaterial3D)
	var result:StandardMaterial3D=material.duplicate()
	assert((result.albedo_texture!=null)==bool(props.textured))
	var color=result.albedo_color
	color.a=float(props.opacity)
	result.albedo_color=color
	match props.mode:
		"BLEND":result.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		"MASK":
			result.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			result.alpha_scissor_threshold=float(props.cutoff)
		"OPAQUE":result.transparency=BaseMaterial3D.TRANSPARENCY_DISABLED
		_:assert(false,"Unknown source alpha mode")
	return result

# Restore only specific scalar factors with exact source GLB/packed
# material identity. No generated metallic/reflection map or alpha guess.
func apply_pbr(material:Material,props:Dictionary) -> Material:
	if props.is_empty():return material
	assert(material is StandardMaterial3D)
	var result:StandardMaterial3D=material.duplicate()
	result.roughness=float(props.roughness)
	result.metallic=float(props.metallic)
	return result

func read(stream: StreamPeerBuffer):
	return stream.get_data(stream.get_u32())[1]

func mesh(id: String, walls = null) -> ArrayMesh:
	return upload(decode(id,walls))

# Workers may decompress, decode images and extract collision faces. Only
# the main thread touches rendering resources when the request is current.
func upload(parts):
	var mesh=ArrayMesh.new()
	for part in parts.size():
		var entry=parts[part]
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,entry[0],[],entry[1])
		mesh.surface_set_material(part,apply_pbr(apply_alpha(upload_material(entry[2]),entry[3]),entry[4]))
	return mesh

func decode(id: String, walls = null):
	# AUX is a reserved device on Windows, even before a filename extension.
	var filename="model_"+id if id.begins_with("AUX.") else id
	var file = FileAccess.open("res://world/"+filename+".fm",FileAccess.READ)
	var size = file.get_32()
	var count = file.get_32()
	var stream = StreamPeerBuffer.new()
	stream.data_array = file.get_buffer(file.get_length()-8).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var result = []
	var alpha:Dictionary=surface_alpha.get(id,{})
	var pbr:Dictionary=surface_pbr.get(id,{})
	for part in count:
		var a = []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = read(stream).to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = read(stream).to_vector3_array()
		var rgba: PackedByteArray = read(stream)
		var colors = PackedColorArray()
		colors.resize(rgba.size()/4)
		for j in colors.size():
			colors[j] = Color8(rgba[4*j],rgba[4*j+1],rgba[4*j+2])
		a[Mesh.ARRAY_COLOR] = colors
		var uv: PackedByteArray = read(stream)
		if not uv.is_empty():
			a[Mesh.ARRAY_TEX_UV] = uv.to_vector2_array()
		a[Mesh.ARRAY_INDEX] = read(stream).to_int32_array()
		if id.begins_with("land"):
			if grid.is_empty():
				grid=FileAccess.get_file_as_bytes("res://world/grid.fm").decompress(128*96*6*4,FileAccess.COMPRESSION_DEFLATE).to_int32_array()
			a[Mesh.ARRAY_INDEX]=grid
		if owners.has(id):
			var runs=owners[id]
			var slots=PackedVector2Array()
			slots.resize(colors.size())
			for i in range(0,runs.size(),2):
				var end=int(runs[i+2]) if i+2<runs.size() else slots.size()
				for j in range(int(runs[i]),end):slots[j]=Vector2(runs[i+1],0)
			a[Mesh.ARRAY_TEX_UV2]=slots
		var lods={}
		if detail.has(id):
			var runs=detail[id][part]
			if not runs.is_empty():
				var near_ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
				var far_ix=PackedInt32Array()
				for r in range(0,runs.size(),2):
					far_ix.append_array(near_ix.slice(int(runs[r]),int(runs[r]+runs[r+1])))
				lods[.12]=far_ix
				saved_faces+=int((near_ix.size()-far_ix.size())/3.)
		var tex_payload=read(stream)
		var mat=decode_material(tex_payload)
		var props:Dictionary=alpha.get(str(part),{})
		var pbr_props:Dictionary=pbr.get(str(part),{})
		if not pbr_props.is_empty():
			if pbr_props.imageKey==null:assert(tex_payload.is_empty(),id)
			else:assert(tex_payload.size()==25 and tex_payload.slice(1).get_string_from_ascii()==pbr_props.imageKey,id)
		if props.is_empty() and pbr_props.is_empty() and (walls!=null or detail.has(id)) and mat is Material and mat==solid:mat=plaster
		result.append([a,lods,mat,props,pbr_props])
		if walls!=null:
			var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			for i in range(0,ix.size(),3):
				var u=p[ix[i]]
				var v=p[ix[i+1]]
				var w=p[ix[i+2]]
				if minf(u.y,minf(v.y,w.y))>5.0: continue
				var n=(v-u).cross(w-u)
				if n.length_squared()<0.09 or absf(n.normalized().y)>0.85: continue
				walls.append(u)
				walls.append(v)
				walls.append(w)
	return result
