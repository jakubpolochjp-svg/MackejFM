extends Node3D
# Bounds in metres, relative to world origin. Collision samples every 2 m.
const W=3201
const D=1921
var samples:PackedFloat32Array
var water=Image.new()
var populated={}
var live={}
var todo=[]
var focus=Vector2.INF
var library
var facade
var overview
var owner_collision_records={}
var owner_ids_by_block={}

func initialize(loader,region,material):
	library=loader
	facade=material
	var bytes=FileAccess.get_file_as_bytes("res://world/outer.fm").decompress(W*D*4,FileAccess.COMPRESSION_DEFLATE)
	samples=bytes.to_float32_array()
	var relief=Image.create_from_data(W,D,false,Image.FORMAT_RF,bytes)
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://region.gdshader")
	preload("res://street_detail.gd").bind_ground(mat)
	var status=water.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/roads.fm"))
	assert(status==OK)
	mat.set_shader_parameter("streets",ImageTexture.create_from_image(water))
	water.convert(Image.FORMAT_R8)
	mat.set_shader_parameter("atlas",loader.material(FileAccess.get_file_as_bytes("res://world/fields.fm")).albedo_texture)
	mat.set_shader_parameter("relief",ImageTexture.create_from_image(relief))
	mat.set_shader_parameter("extent",Vector2(6400,3840))
	mat.set_shader_parameter("spacing",2.)
	mat.set_shader_parameter("north",1808.)
	overview=loader.material(FileAccess.get_file_as_bytes("res://world/overview.fm")).albedo_texture
	var bounds=preload("res://terrain_bounds.gd").new("outer",bytes,50*40)
	for z in range(-8,32):
		for x in 50:
			if z>=0 and z<21 and x<16:continue
			var tile=MeshInstance3D.new()
			tile.position=Vector3(-1070+x*128,0,-1040+z*96)
			tile.mesh=region.low
			tile.material_override=mat
			tile.custom_aabb=bounds.box((z+8)*50+x)
			region.tiles[Vector2i(x,z)]=tile
			add_child(tile)
	if FileAccess.file_exists("res://world/daisy_collision_sources.fm"):
		var d=JSON.parse_string(FileAccess.get_file_as_string("res://world/daisy_collision_sources.fm"))
		assert(d.schema==1);owner_collision_records=d.blocks
	if FileAccess.file_exists("res://world/legacy_arcade_collision_sources.fm"):
		var d=JSON.parse_string(FileAccess.get_file_as_string("res://world/legacy_arcade_collision_sources.fm"))
		assert(d.schema==1)
		for key in d.blocks:
			assert(not owner_collision_records.has(key),key)
			owner_collision_records[key]=d.blocks[key]
	for rec in JSON.parse_string(FileAccess.get_file_as_string("res://world/suburbs.fm")):
		var parts=rec[0].split("_")
		populated[Vector2i(int(parts[1]),int(parts[2]))]=rec[0]
		owner_ids_by_block[rec[0]]=rec[1]

func height(x,z):
	var u=clampf((x+1070)*.5,0,3199.999)
	var v=clampf((z+1808)*.5,0,1919.999)
	var i=int(v)*W+int(u)
	return lerpf(lerpf(samples[i],samples[i+1],u-int(u)),lerpf(samples[i+W],samples[i+W+1],u-int(u)),v-int(v))

func is_water(p):
	return water.get_pixel(clampi(int(p.x+1070),0,6399),clampi(int(p.z+1808),0,3839)).r>.9

func distance_sq(cell):
	return (Vector2(cell)*96+Vector2(48,48)).distance_squared_to(focus)

func prioritize(p):
	focus=Vector2(p.x+1110,p.z+1070)
	for cell in live.keys():
		if distance_sq(cell)>500*500:
			live[cell].queue_free()
			live.erase(cell)
	todo.clear()
	var sector=Vector2i((focus/96).floor())
	for x in range(sector.x-5,sector.x+6):
		for z in range(sector.y-5,sector.y+6):
			var cell=Vector2i(x,z)
			if populated.has(cell) and not live.has(cell) and distance_sq(cell)<435*435:
				todo.append(cell)
	todo.sort_custom(func(a,b):return distance_sq(a)>distance_sq(b))
	while not todo.is_empty() and distance_sq(todo.back())<135*135:poll()

func poll():
	if todo.is_empty():return
	var cell=todo.pop_back()
	var body=StaticBody3D.new()
	var m=MeshInstance3D.new()
	m.mesh=library.mesh(populated[cell])
	m.material_override=facade
	m.visibility_range_end=335
	m.visibility_range_end_margin=22
	body.add_child(m)
	var collision=CollisionShape3D.new()
	var id=populated[cell]
	if owner_collision_records.has(id):
		var records=owner_collision_records[id];var slots={}
		for row in records:slots[int(row.slot)]=true
		var arrays=m.mesh.surface_get_arrays(0);var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX];var own:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
		assert(own.size()==v.size() and m.mesh.get_surface_count()==1)
		var retained=PackedVector3Array();var removed=0;var seen_slots={}
		for i in range(0,ix.size(),3):
			var slot=int(own[ix[i]].x)
			assert(slot==int(own[ix[i+1]].x) and slot==int(own[ix[i+2]].x))
			if slots.has(slot):removed+=1;seen_slots[slot]=true;continue
			retained.append(v[ix[i]]);retained.append(v[ix[i+1]]);retained.append(v[ix[i+2]])
		assert(removed>0 and seen_slots.size()==slots.size() and slots.size()==records.size())
		if retained.is_empty():
			# A complete sole/multi-owner block may use only the verified source
			# colliders. Never drop a remaining unaccounted cadastral owner.
			var replaced=[]
			for row in records:replaced.append(row.mapId)
			replaced.sort()
			var expected:Array=owner_ids_by_block[id].duplicate();expected.sort()
			assert(replaced==expected and removed*3==ix.size(),String(id))
		else:
			var hull=ConcavePolygonShape3D.new();hull.set_faces(retained);collision.shape=hull
		for row in records:
			var payload=FileAccess.get_file_as_bytes("res://world/"+row.file)
			assert(library.inline_key(payload)=="inline:"+String(row.sha256))
			var faces=payload.to_vector3_array();assert(faces.size()==int(row.triangles)*3)
			var cs=CollisionShape3D.new();cs.name="Source_"+row.mapId.replace(".","_")
			var exact=ConcavePolygonShape3D.new();exact.set_faces(faces);exact.backface_collision=true;cs.shape=exact
			cs.position=Vector3(row.pivot[0],row.pivot[1],row.pivot[2]);body.add_child(cs)
	else:collision.shape=m.mesh.create_trimesh_shape()
	if SITE_RANGES.has(id):
		m.mesh=without_site_proxy(id,m.mesh)
		# Keep cadastral apartment walls. Shell needs an open forecourt.
		if id=="suburb_27_18":
			assert(not owner_collision_records.has(id))
			collision.shape=m.mesh.create_trimesh_shape()
	if collision.shape!=null:
		collision.shape.backface_collision=true
		body.add_child(collision)
	else:
		assert(owner_collision_records.has(id) and not SITE_RANGES.has(id))
		collision.free()
	add_child(body)
	live[cell]=body

# Only the specified cadastral groups change. Preserve surrounding owners,
# including the existing DOT store next to the drive-through canopy.
const SITE_RANGES={
	"suburb_25_19":[675,[[576,675]]],
	"suburb_25_20":[510,[[78,234],[312,510]]],
	"suburb_27_18":[113,[[56,113]]]
}
func without_site_proxy(id,mesh):
	var arrays=mesh.surface_get_arrays(0)
	var ranges=SITE_RANGES[id]
	assert(mesh.get_surface_count()==1 and arrays[Mesh.ARRAY_VERTEX].size()==ranges[0])
	var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var kept=PackedInt32Array()
	for i in range(0,indices.size(),3):
		var remove=false
		for span in ranges[1]:
			var matches=0
			for j in 3:
				if indices[i+j]>=span[0] and indices[i+j]<span[1]:matches+=1
			assert(matches==0 or matches==3)
			if matches==3:remove=true
		if not remove:kept.append_array(indices.slice(i,i+3))
	assert(not kept.is_empty() and kept.size()<indices.size())
	arrays[Mesh.ARRAY_INDEX]=kept
	var result=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return result
