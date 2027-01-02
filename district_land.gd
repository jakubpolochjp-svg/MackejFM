extends Node3D
const WEST=-1070
const NORTH=-1040
const WIDTH=2048
const DEPTH=2016
var network=Image.new()
var streets:Texture2D
var atlas:Texture2D
var tiles={}
var active={}
var high:ArrayMesh
var low:ArrayMesh
var focus=Vector2.INF

func initialize(loader):
	var bytes=FileAccess.get_file_as_bytes("res://world/region.fm").decompress((WIDTH+1)*(DEPTH+1)*4,FileAccess.COMPRESSION_DEFLATE)
	var relief=Image.create_from_data(WIDTH+1,DEPTH+1,false,Image.FORMAT_RF,bytes)
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://region.gdshader")
	preload("res://street_detail.gd").bind_ground(mat)
	preload("res://street_detail.gd").bind_center(mat,"mistek")
	atlas=loader.material(FileAccess.get_file_as_bytes("res://world/district.fm")).albedo_texture
	var status=network.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/streets.fm"))
	assert(status==OK)
	streets=ImageTexture.create_from_image(network)
	network.convert(Image.FORMAT_R8)
	mat.set_shader_parameter("streets",streets)
	mat.set_shader_parameter("atlas",atlas)
	mat.set_shader_parameter("relief",ImageTexture.create_from_image(relief))
	# Exact original lower shoulder polygon terrain material only: no grass
	# showing through its already physically supported paved surface.
	if FileAccess.file_exists("res://world/rubik75_shoulder_visual_mask.fm"):
		var shoulder_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik75_shoulder_visual_mask_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik50_shoulders.fm")==shoulder_report.shouldersSHA256)
		assert(FileAccess.get_sha256("res://world/rubik75_shoulder_visual_mask.fm")==shoulder_report.maskSHA256)
		var shoulder_mask=Image.new();assert(shoulder_mask.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/rubik75_shoulder_visual_mask.fm"))==OK)
		mat.set_shader_parameter("rubik_shoulder_mask",ImageTexture.create_from_image(shoulder_mask))
		mat.set_shader_parameter("rubik_shoulder_origin",Vector2(shoulder_report.originXZ[0],shoulder_report.originXZ[1]))
		mat.set_shader_parameter("rubik_shoulder_size",Vector2(shoulder_report.sizeM[0],shoulder_report.sizeM[1]))
		mat.set_shader_parameter("rubik_shoulder_enabled",true)
	# Conservative original upper-paving material mask; exact source and
	# generated mask hashes ensure no cutout with a stale surface.
	if FileAccess.file_exists("res://world/rubik78_upper_paving_mask.fm"):
		var paving_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik78_upper_paving_mask_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik52_surface.fm")==paving_report.surfaceSHA256)
		assert(FileAccess.get_sha256("res://world/rubik78_upper_paving_mask.fm")==paving_report.maskSHA256)
		var paving_mask=Image.new();assert(paving_mask.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/rubik78_upper_paving_mask.fm"))==OK)
		mat.set_shader_parameter("rubik_upper_paving_mask",ImageTexture.create_from_image(paving_mask))
		mat.set_shader_parameter("rubik_upper_paving_origin",Vector2(paving_report.originXZ[0],paving_report.originXZ[1]))
		mat.set_shader_parameter("rubik_upper_paving_size",Vector2(paving_report.sizeM[0],paving_report.sizeM[1]))
		mat.set_shader_parameter("rubik_upper_height_base",paving_report.heightBaseM)
		mat.set_shader_parameter("rubik_upper_height_range",paving_report.heightRangeM)
		mat.set_shader_parameter("rubik_upper_paving_enabled",true)
	# C401.02 exact north outer edge line bounds, no physical terrain or
	# general city road raster change; share the original asphalt texture.
	if FileAccess.file_exists("res://world/rubik80_north_road_mask.fm"):
		var road_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik80_north_road_mask_qa.json"))
		assert(FileAccess.get_sha256("res://tools/rubik50_cad_evidence.json")==road_report.cadEvidenceSHA256)
		assert(FileAccess.get_sha256("res://world/rubik52_surface.fm")==road_report.sourceSurfaceSHA256)
		assert(FileAccess.get_sha256("res://world/rubik80_north_road_mask.fm")==road_report.maskSHA256)
		var road_mask=Image.new();assert(road_mask.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/rubik80_north_road_mask.fm"))==OK)
		var file=FileAccess.open("res://world/rubik52_surface.fm",FileAccess.READ)
		var bytes_count=file.get_32();var surfaces=file.get_32();assert(surfaces==5)
		var stream=StreamPeerBuffer.new()
		stream.data_array=file.get_buffer(file.get_length()-8).decompress(bytes_count,FileAccess.COMPRESSION_DEFLATE)
		for j in 5:loader.read(stream)
		var texture_bytes=loader.read(stream)
		assert(loader.inline_key(texture_bytes)=="inline:"+String(road_report.asphaltTextureSHA256))
		# Conservative CUZK visible interior north of C401, preserving every
		# previously measured stage80 pixel. Do not copy the shadowed curb.
		if FileAccess.file_exists("res://world/rubik83_north_transition_mask.fm"):
			var extension=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik83_north_transition_qa.json"))
			assert(FileAccess.get_sha256("res://tools/rubik49_user_evidence.json")==extension.registrationSHA256)
			assert(FileAccess.get_sha256("res://tools/rubik80_north_road_mask_qa.json")==extension.existingReportSHA256)
			assert(road_report.maskSHA256==extension.existingMaskSHA256)
			assert(FileAccess.get_sha256("res://world/rubik83_north_transition_mask.fm")==extension.maskSHA256)
			assert(road_mask.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/rubik83_north_transition_mask.fm"))==OK)
			road_report=extension
		mat.set_shader_parameter("rubik_north_asphalt",loader.material(texture_bytes).albedo_texture)
		mat.set_shader_parameter("rubik_north_road_mask",ImageTexture.create_from_image(road_mask))
		mat.set_shader_parameter("rubik_north_road_origin",Vector2(road_report.originXZ[0],road_report.originXZ[1]))
		mat.set_shader_parameter("rubik_north_road_size",Vector2(road_report.sizeM[0],road_report.sizeM[1]))
		mat.set_shader_parameter("rubik_north_road_enabled",true)



	high=loader.mesh("region2")
	low=loader.mesh("region6")
	var bounds=preload("res://terrain_bounds.gd").new("region",bytes,16*21)
	for z in 21:
		for x in 16:
			if x>=7 and x<14 and z>=7 and z<13:continue
			var tile=MeshInstance3D.new()
			tile.position=Vector3(WEST+x*128,0,NORTH+z*96)
			tile.mesh=low
			tile.material_override=mat
			tile.custom_aabb=bounds.box(z*16+x)
			tiles[Vector2i(x,z)]=tile
			add_child(tile)
	return bytes.to_float32_array()

func track(point):
	var p=Vector2(point.x-WEST,point.z-NORTH)
	if p.distance_squared_to(focus)<64:return
	focus=p
	var cell=Vector2i(floori(p.x/128),floori(p.y/96))
	for key in active.keys():
		var corner=Vector2(key)*Vector2(128,96)
		if p.distance_to(p.clamp(corner,corner+Vector2(128,96)))>148:
			tiles[key].mesh=low
			active.erase(key)
	for x in range(cell.x-2,cell.x+3):
		for z in range(cell.y-2,cell.y+3):
			var key=Vector2i(x,z)
			if not tiles.has(key) or active.has(key):continue
			var corner=Vector2(x*128,z*96)
			if p.distance_to(p.clamp(corner,corner+Vector2(128,96)))<115:
				tiles[key].mesh=high
				active[key]=true
