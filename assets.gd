extends RefCounted

var textures := {}
var grid=PackedInt32Array()
var detail=JSON.parse_string(FileAccess.get_file_as_string("res://world/detail.fm"))
var saved_faces=0
var plaster := ShaderMaterial.new()
var solid := StandardMaterial3D.new()

func _init():
	plaster.shader=preload("res://facade.gdshader")
	solid.vertex_color_use_as_albedo = true
	solid.vertex_color_is_srgb = true
	solid.cull_mode = BaseMaterial3D.CULL_DISABLED
	solid.roughness = 0.84

func material(data: PackedByteArray):
	if data.is_empty():
		return solid
	var key = hash(data)
	if textures.has(key):
		var cached=textures[key].get_ref()
		if cached!=null:return cached
	if textures.size()>=96:
		for id in textures.keys():
			if textures[id].get_ref()==null:textures.erase(id)

	var image = Image.new()
	var result = image.load_png_from_buffer(data) if data[0]==137 else image.load_jpg_from_buffer(data)
	assert(result==OK)
	image.generate_mipmaps()
	var mat = solid.duplicate()
	mat.albedo_texture = ImageTexture.create_from_image(image)
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if image.detect_alpha()!=Image.ALPHA_NONE:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	textures[key]=weakref(mat)
	return mat

func read(stream: StreamPeerBuffer):
	return stream.get_data(stream.get_u32())[1]

func mesh(id: String, walls = null) -> ArrayMesh:
	var file = FileAccess.open("res://world/"+id+".fm",FileAccess.READ)
	var size = file.get_32()
	var count = file.get_32()
	var stream = StreamPeerBuffer.new()
	stream.data_array = file.get_buffer(file.get_length()-8).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var result = ArrayMesh.new()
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
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],lods)
		var mat=material(read(stream))
		if walls!=null and mat==solid:mat=plaster
		result.surface_set_material(part,mat)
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
