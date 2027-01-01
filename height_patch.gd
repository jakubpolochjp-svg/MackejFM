extends Node3D
# Streamed extension: checked terrain, surface and overview share one rectangle.
const SIZE=Vector2(128,96)
const NX=65
const NZ=49
const SOURCE_ORIGIN=Vector2(1110,1070)
var directory=""
var source_sha=""
var surface_material:ShaderMaterial
var road_image:Image
var overview:Texture2D
var rect=Rect2()
var records={}
var resident={}
var data_cache={}
# Keep a small immutable LRU of the expensive 2m mesh builds. Collision
# height bytes still go through their source integrity check on every load.
const DETAIL_CACHE_LIMIT=12
var detail_cache={}
var detail_order:Array[Vector2i]=[]
var detail_cache_enabled=true
var detail_fast_enabled=true
static var dense_indices=PackedInt32Array()
var detail_hits=0
var detail_misses=0
var prefetch_builds=0
var distant={}
var external_edges={}
var last_cell=Vector2i(-999,-999)

func digest(bytes:PackedByteArray):
	var ctx=HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	if not bytes.is_empty():ctx.update(bytes)
	return ctx.finish().hex_encode()

func initialize(path:String) -> bool:
	if not records.is_empty() or not resident.is_empty():return false
	directory=path
	var manifest=JSON.parse_string(FileAccess.get_file_as_string(path+"/manifest.json"))
	if not manifest is Dictionary:return false
	if manifest.get("sampleSpacingM",0)!=2:return false
	var tile_size=manifest.get("tileSizeM",[])
	if not tile_size is Array or tile_size.size()!=2 or tile_size[0]!=128 or tile_size[1]!=96:return false
	var bounds=manifest.get("rect",[])
	if not bounds is Array or bounds.size()!=4:return false
	rect=Rect2(Vector2(bounds[0],bounds[1]),Vector2(bounds[2]-bounds[0],bounds[3]-bounds[1]))
	if not rect.has_area():return false
	if int(rect.size.x)%128!=0 or int(rect.size.y)%96!=0:return false
	var parsed={}
	var rows=manifest.get("tiles",[])
	if not rows is Array:return false
	for row in rows:
		if not row is Dictionary or not row.has("file") or not row.has("x") or not row.has("z") or not row.has("samples") or not row.has("sha256") or not row.has("rawSHA256"):return false
		var file:String=row.file
		if file.get_file()!=file or not file.begins_with("height_") or not file.ends_with(".fm"):return false
		var point=Vector2(row.x,row.z)-rect.position
		var key=Vector2i((point/SIZE).floor())
		if point!=Vector2(key)*SIZE or parsed.has(key):return false
		if not rect.has_point(Vector2(row.x,row.z)) or row.samples.size()!=2 or row.samples[0]!=NX or row.samples[1]!=NZ:return false
		parsed[key]=row
	if parsed.size()!=int(rect.size.x/128)*int(rect.size.y/96) or parsed.size()!=int(manifest.get("tileCount",-1)):return false
	records=parsed
	source_sha=manifest.get("sourceSHA256","")
	return true

# Surface data are optional until the city extension is connected. Validate
# both PNG payloads and shared coordinate rectangle before allocating.
func attach_surface(path:String) -> bool:
	if not resident.is_empty() or records.is_empty():return false
	var manifest=JSON.parse_string(FileAccess.get_file_as_string(path+"/manifest.json"))
	if not manifest is Dictionary or manifest.get("sourceSHA256","")!=source_sha:return false
	var b=manifest.get("rect",[])
	if b.size()!=4 or Rect2(Vector2(b[0],b[1]),Vector2(b[2]-b[0],b[3]-b[1]))!=rect:return false
	var images={}
	for name in ["roads.png","fields.png","overview.png"]:
		var rec=manifest.files.get(name,{})
		if rec.is_empty():return false
		var bytes=FileAccess.get_file_as_bytes(path+"/"+name)
		if digest(bytes)!=rec.sha256:return false
		var img=Image.new()
		if img.load_png_from_buffer(bytes)!=OK:return false
		var expected=Vector2i(rect.size) if name=="roads.png" else Vector2i(rect.size*.5)
		if name=="overview.png":expected=Vector2i(rect.size)
		if img.get_size()!=expected:return false
		images[name]=img
	var atlas:Image=images["fields.png"]
	atlas.generate_mipmaps()
	road_image=images["roads.png"]
	overview=ImageTexture.create_from_image(images["overview.png"])
	surface_material=ShaderMaterial.new()
	surface_material.shader=preload("res://patch_surface.gdshader")
	preload("res://street_detail.gd").bind_ground(surface_material)
	surface_material.set_shader_parameter("detail_origin",rect.position-SOURCE_ORIGIN)
	surface_material.set_shader_parameter("extent",rect.size)
	surface_material.set_shader_parameter("streets",ImageTexture.create_from_image(road_image))
	surface_material.set_shader_parameter("atlas",ImageTexture.create_from_image(atlas))
	return true

func contains(world:Vector2,margin=0.):
	if records.is_empty():return false
	var p=world+SOURCE_ORIGIN-rect.position
	return p.x>=margin and p.y>=0. and p.x<=rect.size.x-margin and p.y<=rect.size.y-margin

func surface_at(world:Vector2):
	if road_image==null:return null
	var local=world+SOURCE_ORIGIN-rect.position
	if local.x<0 or local.y<0 or local.x>=rect.size.x or local.y>=rect.size.y:return null
	return road_image.get_pixel(floori(local.x),floori(local.y))

func is_water(world:Vector2):
	var pixel=surface_at(world)
	return null if pixel==null else pixel.r>.9

func cell_for(world:Vector2):
	return Vector2i(((world+SOURCE_ORIGIN-rect.position)/SIZE).floor())

func raw_tile(key:Vector2i) -> PackedFloat32Array:
	if data_cache.has(key):return data_cache[key]
	if not records.has(key):return PackedFloat32Array()
	var row=records[key]
	var packed=FileAccess.get_file_as_bytes(directory+"/"+row.file)
	if digest(packed)!=row.sha256:
		push_error("Height patch packed checksum mismatch")
		return PackedFloat32Array()
	var bytes=packed.decompress(NX*NZ*4,FileAccess.COMPRESSION_DEFLATE)
	if bytes.size()!=NX*NZ*4 or digest(bytes)!=row.rawSHA256:
		push_error("Height patch raw checksum mismatch")
		return PackedFloat32Array()
	var result=bytes.to_float32_array()
	for value in result:
		if not is_finite(value):return PackedFloat32Array()
	return result

func sample_height(world:Vector2):
	var p=world+SOURCE_ORIGIN-rect.position
	if p.x<0 or p.y<0 or p.x>rect.size.x or p.y>rect.size.y:return null
	# Inclusive final edge, no clamping of an outside query into the patch.
	var key=Vector2i(mini(floori(p.x/128),int(rect.size.x/128)-1),mini(floori(p.y/96),int(rect.size.y/96)-1))
	var values=raw_tile(key)
	if values.is_empty():return null
	var local=(p-Vector2(key)*SIZE)*.5
	var i=mini(floori(local.x),NX-2)
	var j=mini(floori(local.y),NZ-2)
	var u=local.x-i
	var v=local.y-j
	return lerpf(lerpf(values[j*NX+i],values[j*NX+i+1],u),lerpf(values[(j+1)*NX+i],values[(j+1)*NX+i+1],u),v)

# Normals use the adjacent tile's next interior sample so the shared edge
# has the same normal from both sides of the mesh. Only exterior patch
# edges use clamped one-sided samples pending neighbouring patches.
func external_sample(edge:String,index:int,default:float):
	if external_edges.has(edge) and index<external_edges[edge].size():return external_edges[edge][index]
	return default

func set_external_edge(edge:String,values:PackedFloat32Array):
	var needed=int(rect.size.x/2)+1 if edge in ["north","south"] else int(rect.size.y/2)+1
	if values.size()!=needed:return false
	for value in values:
		if not is_finite(value):return false
	external_edges[edge]=values
	return refresh_edge_meshes(edge)

func clear_external_edge(edge:String):
	external_edges.erase(edge)
	refresh_edge_meshes(edge)

func refresh_edge_meshes(edge:String):
	var last_x=int(rect.size.x/128)-1
	var last_z=int(rect.size.y/96)-1
	for key in records:
		if not ((edge=="north" and key.y==0) or (edge=="south" and key.y==last_z) or (edge=="west" and key.x==0) or (edge=="east" and key.x==last_x)):continue
		# External join normals changed. Never reuse an earlier edge mesh.
		detail_cache.erase(key)
		detail_order.erase(key)
		if distant.has(key):
			var mesh=mesh_for_tile(key,raw_tile(key),4)
			if mesh==null:return false
			distant[key].mesh=mesh
		if resident.has(key) and resident[key].has_node("Surface"):
			var mesh=detail_mesh(key,raw_tile(key))
			if mesh==null:return false
			resident[key].get_node("Surface").mesh=mesh
	return true

func mesh_for_tile(key:Vector2i,values:PackedFloat32Array,step=1,fast=true):
	var neighbours={}
	for direction in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
		if records.has(key+direction):
			var data=raw_tile(key+direction)
			if data.size()!=NX*NZ:return null
			neighbours[direction]=data
	if step==1 and fast:return dense_mesh(key,values,neighbours)
	var vertices=[]
	var normals=[]
	var uv=[]
	var indices=PackedInt32Array()
	# Shared edge vertices remain at 2 m, even on the 8 m distant LOD.
	# Each coarse outer cell is triangulated as a fan; its outer edge
	# uses every full-resolution sample. This avoids LOD T-junction gaps.
	var vertex_ids={}
	var add_vertex=func(x:int,z:int):
		var coord=Vector2i(x,z)
		if vertex_ids.has(coord):return vertex_ids[coord]
		var center=values[z*NX+x]
		var left=values[z*NX+x-1] if x>0 else (neighbours[Vector2i.LEFT][z*NX+NX-2] if neighbours.has(Vector2i.LEFT) else external_sample("west",key.y*(NZ-1)+z,center))
		var right=values[z*NX+x+1] if x<NX-1 else (neighbours[Vector2i.RIGHT][z*NX+1] if neighbours.has(Vector2i.RIGHT) else external_sample("east",key.y*(NZ-1)+z,center))
		var north=values[(z-1)*NX+x] if z>0 else (neighbours[Vector2i.UP][(NZ-2)*NX+x] if neighbours.has(Vector2i.UP) else external_sample("north",key.x*(NX-1)+x,center))
		var south=values[(z+1)*NX+x] if z<NZ-1 else (neighbours[Vector2i.DOWN][NX+x] if neighbours.has(Vector2i.DOWN) else external_sample("south",key.x*(NX-1)+x,center))
		var id=vertices.size()
		vertices.append(Vector3(x*2-64,center,z*2-48))
		normals.append(Vector3(left-right,4.,north-south).normalized())
		uv.append((Vector2(key)*SIZE+Vector2(x*2,z*2))/rect.size)
		vertex_ids[coord]=id
		return id
	# Packed arrays capture by value in lambdas; use ordinary shared Arrays
	# in the vertex helper below, then convert once when building the mesh.
	for z in range(0,NZ,step):
		for x in range(0,NX,step):
			add_vertex.call(x,z)
	for z in range(0,NZ-1,step):
		for x in range(0,NX-1,step):
			var a=Vector2i(x,z)
			var b=a+Vector2i(step,0)
			var c=a+Vector2i(step,step)
			var d=a+Vector2i(0,step)
			if step==1 or (x>0 and z>0 and x+step<NX-1 and z+step<NZ-1):
				indices.append_array(PackedInt32Array([vertex_ids[a],vertex_ids[b],vertex_ids[d],vertex_ids[b],vertex_ids[c],vertex_ids[d]]))
				continue
			var ring=[a]
			if z==0:
				for i in range(1,step):ring.append(a+Vector2i(i,0))
			ring.append(b)
			if x+step==NX-1:
				for i in range(1,step):ring.append(b+Vector2i(0,i))
			ring.append(c)
			if z+step==NZ-1:
				for i in range(1,step):ring.append(c-Vector2i(i,0))
			ring.append(d)
			if x==0:
				for i in range(1,step):ring.append(d-Vector2i(0,i))
			var center=add_vertex.call(x+step/2,z+step/2)
			for i in ring.size():
				var p=ring[i]
				var q=ring[(i+1)%ring.size()]
				indices.append_array(PackedInt32Array([center,add_vertex.call(p.x,p.y),add_vertex.call(q.x,q.y)]))
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=PackedVector3Array(vertices)
	arrays[Mesh.ARRAY_NORMAL]=PackedVector3Array(normals)
	arrays[Mesh.ARRAY_TEX_UV]=PackedVector2Array(uv)
	arrays[Mesh.ARRAY_INDEX]=indices
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

# The full-detail grid always uses the same row-major topology. Avoid
# thousands of dictionary lookups, lambda calls and index-array allocations
# on cold tile loads. This preserves the original exact vertex ordering.
func dense_mesh(key:Vector2i,values:PackedFloat32Array,neighbours:Dictionary):
	var vertices=PackedVector3Array()
	var normals=PackedVector3Array()
	var uv=PackedVector2Array()
	vertices.resize(NX*NZ)
	normals.resize(NX*NZ)
	uv.resize(NX*NZ)
	var left_tile:PackedFloat32Array=neighbours.get(Vector2i.LEFT,PackedFloat32Array())
	var right_tile:PackedFloat32Array=neighbours.get(Vector2i.RIGHT,PackedFloat32Array())
	var north_tile:PackedFloat32Array=neighbours.get(Vector2i.UP,PackedFloat32Array())
	var south_tile:PackedFloat32Array=neighbours.get(Vector2i.DOWN,PackedFloat32Array())
	for z in NZ:
		for x in NX:
			var i=z*NX+x
			var center=values[i]
			var left=values[i-1] if x>0 else (left_tile[z*NX+NX-2] if not left_tile.is_empty() else external_sample("west",key.y*(NZ-1)+z,center))
			var right=values[i+1] if x<NX-1 else (right_tile[z*NX+1] if not right_tile.is_empty() else external_sample("east",key.y*(NZ-1)+z,center))
			var north=values[i-NX] if z>0 else (north_tile[(NZ-2)*NX+x] if not north_tile.is_empty() else external_sample("north",key.x*(NX-1)+x,center))
			var south=values[i+NX] if z<NZ-1 else (south_tile[NX+x] if not south_tile.is_empty() else external_sample("south",key.x*(NX-1)+x,center))
			vertices[i]=Vector3(x*2-64,center,z*2-48)
			normals[i]=Vector3(left-right,4.,north-south).normalized()
			uv[i]=(Vector2(key)*SIZE+Vector2(x*2,z*2))/rect.size
	if dense_indices.is_empty():
		dense_indices.resize((NX-1)*(NZ-1)*6)
		var k=0
		for z in NZ-1:
			for x in NX-1:
				var i=z*NX+x
				dense_indices[k]=i
				dense_indices[k+1]=i+1
				dense_indices[k+2]=i+NX
				dense_indices[k+3]=i+1
				dense_indices[k+4]=i+NX+1
				dense_indices[k+5]=i+NX
				k+=6
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_INDEX]=dense_indices
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

func clear_detail_cache():
	detail_cache.clear()
	detail_order.clear()

func detail_mesh(key:Vector2i,values:PackedFloat32Array):
	if values.size()!=NX*NZ:return null
	if detail_cache_enabled and detail_cache.has(key):
		detail_hits+=1
		detail_order.erase(key)
		detail_order.append(key)
		return detail_cache[key]
	detail_misses+=1
	var mesh=mesh_for_tile(key,values,1,detail_fast_enabled)
	if mesh==null or not detail_cache_enabled:return mesh
	detail_cache[key]=mesh
	detail_order.append(key)
	while detail_order.size()>DETAIL_CACHE_LIMIT:
		var old=detail_order.pop_front()
		detail_cache.erase(old)
	return mesh

# Prepare at most one upcoming mesh, never its physics collider. The
# caller shares one request across all patches per quiet streaming tick.
func prefetch_detail(ahead:Vector2) -> bool:
	if not detail_cache_enabled or surface_material==null:return false
	var center=cell_for(ahead)
	if center==last_cell:return false
	var best=Vector2i(-999,-999)
	var distance=INF
	for x in range(center.x-1,center.x+2):
		for z in range(center.y-1,center.y+2):
			var key=Vector2i(x,z)
			if not records.has(key) or resident.has(key) or detail_cache.has(key):continue
			var pos=rect.position+Vector2(key)*SIZE+SIZE*.5-SOURCE_ORIGIN
			var d=pos.distance_squared_to(ahead)
			if d<distance:
				best=key
				distance=d
	if not records.has(best):return false
	var data=raw_tile(best)
	if data.is_empty():return false
	if detail_mesh(best,data)==null:return false
	prefetch_builds+=1
	return true

func build_distant() -> bool:
	if surface_material==null or not distant.is_empty() or not resident.is_empty():return false
	# All 64 tiles have an inexpensive 8 m view. Full 2 m meshes are
	# switched in only where collision is resident. Shared edges have
	# identical samples at each common vertex.
	for key in records:
		var data=raw_tile(key)
		if data.is_empty():
			data_cache.clear()
			return false
		data_cache[key]=data
	var prepared={}
	for key in records:
		var mesh=mesh_for_tile(key,data_cache[key],4)
		if mesh==null:
			data_cache.clear()
			return false
		prepared[key]=mesh
	data_cache.clear()
	for key in prepared:
		var visual=MeshInstance3D.new()
		var pos=rect.position+Vector2(key)*SIZE+SIZE*.5-SOURCE_ORIGIN
		visual.position=Vector3(pos.x,0,pos.y)
		visual.mesh=prepared[key]
		visual.material_override=surface_material
		visual.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(visual)
		distant[key]=visual
	return true

func install(key:Vector2i,values:PackedFloat32Array,mesh=null) -> bool:
	if values.size()!=NX*NZ:return false
	data_cache[key]=values
	var half=PackedFloat32Array()
	half.resize(values.size())
	for i in values.size():half[i]=values[i]*.5
	var shape=HeightMapShape3D.new()
	shape.map_width=NX
	shape.map_depth=NZ
	shape.map_data=half
	var collider=CollisionShape3D.new()
	collider.shape=shape
	collider.scale=Vector3.ONE*2
	var body=StaticBody3D.new()
	var pos=rect.position+Vector2(key)*SIZE+SIZE*.5-SOURCE_ORIGIN
	body.position=Vector3(pos.x,0,pos.y)
	body.add_child(collider)
	if mesh!=null:
		var view=MeshInstance3D.new()
		view.mesh=mesh
		view.material_override=surface_material
		view.name="Surface"
		body.add_child(view)
	add_child(body)
	resident[key]=body
	if distant.has(key):distant[key].hide()
	return true

func follow(world:Vector2) -> bool:
	var center=cell_for(world)
	if center==last_cell:return true
	# Preflight the complete destination before changing resident collision.
	var prepared={}
	var meshes={}
	for x in range(center.x-1,center.x+2):
		for z in range(center.y-1,center.y+2):
			var key=Vector2i(x,z)
			if records.has(key) and not resident.has(key):
				var data=raw_tile(key)
				if data.is_empty():return false
				prepared[key]=data
				if surface_material!=null:
					var mesh=detail_mesh(key,data)
					if mesh==null:return false
					meshes[key]=mesh
	for key in resident.keys():
		if abs(key.x-center.x)>1 or abs(key.y-center.y)>1:
			var body=resident[key]
			remove_child(body)
			body.queue_free()
			resident.erase(key)
			data_cache.erase(key)
			if distant.has(key):distant[key].show()
	for key in prepared:
		if not install(key,prepared[key],meshes.get(key)):return false
	last_cell=center
	return true
