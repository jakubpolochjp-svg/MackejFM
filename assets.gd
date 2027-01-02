extends RefCounted

var textures := {}
# Scan weak entries periodically rather than on every cache miss.
const PRUNE_INTERVAL=96
var texture_prune_at=PRUNE_INTERVAL
var variant_prune_at=PRUNE_INTERVAL
var texture_lock=Mutex.new()
var maps_lock=Mutex.new()
var stats_lock=Mutex.new()
var variants={}
var variant_hits=0
var variant_creates=0
var grid=PackedInt32Array()
var detail=JSON.parse_string(FileAccess.get_file_as_string("res://world/detail.fm"))
var owners={}
var surface_alpha={}
var surface_pbr={}
var imported_pbr={}
var legacy_facades={}
var square_glass=JSON.parse_string(FileAccess.get_file_as_string("res://world/mistek_glass.fm"))
var legacy_map_index={}
var castle_gate_patch={}
# Shared source canvases need a stable base reference; material
# variants otherwise outlive the weak base and upload the image twice.
var legacy_materials={}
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
	if FileAccess.file_exists("res://world/legacy_import_alpha.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/legacy_import_alpha.fm"))
		assert(data.schema==1)
		surface_alpha.merge(data.models)
	if FileAccess.file_exists("res://world/material_pbr.fm"):
		var pbr_data=JSON.parse_string(FileAccess.get_file_as_string("res://world/material_pbr.fm"))
		assert(pbr_data.schema==1)
		surface_pbr=pbr_data.models
	if FileAccess.file_exists("res://world/zamecke_archived_texture_pbr.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_archived_texture_pbr.fm"))
		assert(data.schema==1)
		for id in data.models:
			assert(not surface_pbr.has(id))
		surface_pbr.merge(data.models)
	if FileAccess.file_exists("res://world/daisy_import_pbr.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/daisy_import_pbr.fm"))
		assert(data.schema==1)
		imported_pbr=data.models
	if FileAccess.file_exists("res://world/legacy_import_pbr.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/legacy_import_pbr.fm"))
		assert(data.schema==1)
		imported_pbr.merge(data.models)
	if FileAccess.file_exists("res://world/zamecke_measured_shells_pbr.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_measured_shells_pbr.fm"))
		assert(data.schema==1)
		for id in data.models:assert(not imported_pbr.has(id))
		imported_pbr.merge(data.models)
	if FileAccess.file_exists("res://world/legacy_map_index.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/legacy_map_index.fm"))
		assert(data.schema==1)
		legacy_map_index=data.images
	if FileAccess.file_exists("res://world/castle_gate_collision_patch.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/castle_gate_collision_patch.fm"))
		assert(data.schema==1 and data.id=="BU.29274925")
		assert(FileAccess.get_sha256("res://world/BU.29274925.fm")==data.sourcePackedSHA256)
		castle_gate_patch=data
	if FileAccess.file_exists("res://world/legacy_facades.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/legacy_facades.fm"))
		assert(data.schema==1)
		legacy_facades=data.models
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

func cached_material(key):
	texture_lock.lock()
	var cached=legacy_materials.get(key)
	if cached==null:cached=textures[key].get_ref() if textures.has(key) else null
	texture_lock.unlock()
	return cached

func trim_texture_cache():
	texture_lock.lock()
	if textures.size()>=texture_prune_at:
		for id in textures.keys():
			if textures[id].get_ref()==null:textures.erase(id)
		texture_prune_at=textures.size()+PRUNE_INTERVAL
	texture_lock.unlock()

func inline_key(data:PackedByteArray)->String:
	var context=HashingContext.new()
	context.start(HashingContext.HASH_SHA256)
	context.update(data)
	return "inline:"+context.finish().hex_encode()

func decode_material(data: PackedByteArray):
	if data.is_empty():
		return solid
	var shared=data.size()==25 and data[0]==64
	var key=data.slice(1).get_string_from_ascii() if shared else inline_key(data)
	var cached=cached_material(key)
	if cached!=null:return cached
	trim_texture_cache()

	if shared:
		if legacy_map_index.has(key):
			assert(not map_index.has(key))
			var info=legacy_map_index[key]
			data=FileAccess.get_file_as_bytes("res://world/legacy_maps/"+key+".fm")
			assert(data.size()==int(info.bytes) and inline_key(data)=="inline:"+String(info.sha256),key)
		else:
			var part=map_index[key]
			maps_lock.lock()
			maps.seek(int(part[0]))
			data=maps.get_buffer(int(part[1]))
			maps_lock.unlock()
	var image = Image.new()
	var result = image.load_png_from_buffer(data) if data[0]==137 else image.load_jpg_from_buffer(data)
	assert(result==OK)
	image.generate_mipmaps()
	return [key,image]

func upload_material(source):
	if not source is Array:return source
	var key=source[0]
	var cached=cached_material(key)
	if cached!=null:return cached
	var image=source[1]
	var mat = solid.duplicate()
	mat.albedo_texture = ImageTexture.create_from_image(image)
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if image.detect_alpha()!=Image.ALPHA_NONE:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	texture_lock.lock()
	textures[key]=weakref(mat)
	if legacy_map_index.has(key):legacy_materials[key]=mat
	texture_lock.unlock()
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

# Main-thread-only immutable material variants. Sharing is safe only when
# base material identity and every applied shader property match. Weak refs
# let streamed-out meshes and their textures be freed normally.
func material_variant(base:Material,alpha:Dictionary,pbr:Dictionary)->Material:
	if alpha.is_empty() and pbr.is_empty():return base
	assert(base is StandardMaterial3D)
	if not alpha.is_empty():assert((base.albedo_texture!=null)==bool(alpha.textured))
	var a=[] if alpha.is_empty() else [alpha.mode,float(alpha.opacity),float(alpha.get("cutoff",0.))]
	var b=[] if pbr.is_empty() else [float(pbr.roughness),float(pbr.metallic)]
	var key=str(base.get_instance_id())+"|"+JSON.stringify(a,"",true,true)+"|"+JSON.stringify(b,"",true,true)
	if variants.has(key):
		var cached=variants[key].get_ref()
		if cached!=null:variant_hits+=1;return cached
	if variants.size()>=variant_prune_at:
		for k in variants.keys():
			if variants[k].get_ref()==null:variants.erase(k)
		variant_prune_at=variants.size()+PRUNE_INTERVAL
	var result=apply_pbr(apply_alpha(base,alpha),pbr)
	variants[key]=weakref(result)
	variant_creates+=1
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
		mesh.surface_set_material(part,material_variant(upload_material(entry[2]),entry[3],entry[4]))
	return mesh

# FM stores RGBA bytes, but facade opacity belongs to the material.
# Preserve Color8(r,g,b) semantics even if a source alpha byte is zero.
static func vertex_colors(rgba:PackedByteArray)->PackedColorArray:
	var n=rgba.size()>>2
	if n<64:
		var small=PackedColorArray()
		small.resize(n)
		for j in n:small[j]=Color8(rgba[4*j],rgba[4*j+1],rgba[4*j+2])
		return small
	# CPU-only image. Cap the row width for large meshes such as the castle.
	var width=n if n<=16384 else 1024
	var height=ceili(float(n)/width)
	if width*height!=n:
		rgba=rgba.duplicate()
		rgba.resize(width*height*4)
	var image=Image.create_from_data(width,height,false,Image.FORMAT_RGBA8,rgba)
	if image.detect_alpha()!=Image.ALPHA_NONE:image.convert(Image.FORMAT_RGB8)
	image.convert(Image.FORMAT_RGBAF)
	var colors=image.get_data().to_color_array()
	if colors.size()!=n:colors.resize(n)
	return colors

func decode(id: String, walls = null):
	# AUX is a reserved device on Windows, even before a filename extension.
	var filename="model_"+id if id.begins_with("AUX.") else id
	var file = FileAccess.open("res://world/"+filename+".fm",FileAccess.READ)
	var size = file.get_32()
	var count = file.get_32()
	var stream = StreamPeerBuffer.new()
	stream.data_array = file.get_buffer(file.get_length()-8).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var result = []
	# Separate workers own separate batches. Materials can vary by surface,
	# while the raw image only needs to be expanded once before upload.
	var batch_images={}
	var square_parts={}
	if square_glass.has(id):
		var info=square_glass[id]
		if FileAccess.get_sha256("res://world/"+filename+".fm")==info.sha:square_parts=info.parts
	var legacy_parts=[]
	if legacy_facades.has(id):
		var record=legacy_facades[id]
		var payload=FileAccess.get_file_as_bytes("res://world/"+String(record.path))
		assert(inline_key(payload)=="inline:"+String(record.sha256),id)
		legacy_parts=JSON.parse_string(payload.get_string_from_utf8())
		assert(legacy_parts.size()==count,id)
	var alpha:Dictionary=surface_alpha.get(id,{})
	var pbr:Dictionary=surface_pbr.get(id,imported_pbr.get(id,{}))
	var gate_patches={} if id!="BU.29274925" else castle_gate_patch.get("parts",{})
	var gate_count=0
	for part in count:
		var a = []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = read(stream).to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = read(stream).to_vector3_array()
		var rgba: PackedByteArray = read(stream)
		var colors:PackedColorArray
		if legacy_parts.is_empty():
			colors=vertex_colors(rgba)
		else:
			colors=PackedColorArray()
			colors.resize(rgba.size()>>2)
			var source=legacy_parts[part]
			assert(int(source.vertices)==colors.size(),id)
			var tags:PackedByteArray=Marshalls.base64_to_raw(source.payload).decompress(int(source.packedSize),FileAccess.COMPRESSION_DEFLATE)
			assert(tags.size()==colors.size()*5,id)
			var exact_glass=PackedVector2Array();exact_glass.resize(colors.size())
			for k in colors.size():
				colors[k]=Color8(tags[k*5],tags[k*5+1],tags[k*5+2])
				exact_glass[k]=Vector2(float(tags[k*5+3])/255.,float(tags[k*5+4])/255.)
			a[Mesh.ARRAY_TEX_UV2]=exact_glass
		if square_parts.has(str(part)):
			var tags=square_parts[str(part)].data
			var glazing=PackedVector2Array()
			glazing.resize(colors.size())
			for k in range(0,tags.size(),3):
				glazing[int(tags[k])]=Vector2(tags[k+1]/255.,tags[k+2]/255.)
			a[Mesh.ARRAY_TEX_UV2]=glazing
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
				stats_lock.lock()
				saved_faces+=int((near_ix.size()-far_ix.size())/3.)
				stats_lock.unlock()
		var tex_payload=read(stream)
		var mat
		if tex_payload.size()==25 and tex_payload[0]==64:
			var image_key=tex_payload.slice(1).get_string_from_ascii()
			if not batch_images.has(image_key):
				batch_images[image_key]=decode_material(tex_payload)
			mat=batch_images[image_key]
		else:
			mat=decode_material(tex_payload)
		var props:Dictionary=alpha.get(str(part),{})
		var pbr_props:Dictionary=pbr.get(str(part),{})
		if not pbr_props.is_empty():
			if pbr_props.has("inlineSHA256"):
				assert(not tex_payload.is_empty() and inline_key(tex_payload)=="inline:"+String(pbr_props.inlineSHA256),id)
			elif pbr_props.imageKey==null:assert(tex_payload.is_empty(),id)
			else:assert(tex_payload.size()==25 and tex_payload.slice(1).get_string_from_ascii()==pbr_props.imageKey,id)
		if props.is_empty() and pbr_props.is_empty() and (walls!=null or detail.has(id)) and mat is Material and mat==solid:mat=plaster
		result.append([a,lods,mat,props,pbr_props])
		if walls!=null:
			var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var part_gate:Dictionary=gate_patches.get(str(part),{})
			for i in range(0,ix.size(),3):
				var u=p[ix[i]]
				var v=p[ix[i+1]]
				var w=p[ix[i+2]]
				if minf(u.y,minf(v.y,w.y))>5.0: continue
				var n=(v-u).cross(w-u)
				if n.length_squared()<0.09 or absf(n.normalized().y)>0.85: continue
				var patch=null if part_gate.is_empty() else part_gate.get(str(int(i/3.0)),null)
				if patch!=null:
					var old:Vector3
					var points=[u,v,w]
					for j in 3:
						old=Vector3(patch.original[j*3],patch.original[j*3+1],patch.original[j*3+2])
						assert(old.distance_to(points[j])<.00001,"Castle gate source changed")
					var repl=patch.replacement
					for j in range(0,repl.size(),3):
						walls.append(Vector3(repl[j],repl[j+1],repl[j+2]))
					gate_count+=1
					continue
				walls.append(u)
				walls.append(v)
				walls.append(w)
	if walls!=null and not gate_patches.is_empty():assert(gate_count==int(castle_gate_patch.sourceFaces))
	return result
