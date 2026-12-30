extends Node3D
# Experimental streamed collision height patch. Not attached to the city
# until the surface and connectivity pipeline is implemented and checked.
const SIZE=Vector2(128,96)
const NX=65
const NZ=49
const SOURCE_ORIGIN=Vector2(1110,1070)
var directory=""
var rect=Rect2()
var records={}
var resident={}
var data_cache={}
var last_cell=Vector2i(-999,-999)

func digest(bytes:PackedByteArray):
	var ctx=HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(bytes)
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
	return true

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

func install(key:Vector2i,values:PackedFloat32Array) -> bool:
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
	add_child(body)
	resident[key]=body
	return true

func follow(world:Vector2) -> bool:
	var center=cell_for(world)
	if center==last_cell:return true
	# Preflight the complete destination before changing resident collision.
	var prepared={}
	for x in range(center.x-1,center.x+2):
		for z in range(center.y-1,center.y+2):
			var key=Vector2i(x,z)
			if records.has(key) and not resident.has(key):
				var data=raw_tile(key)
				if data.is_empty():return false
				prepared[key]=data
	for key in resident.keys():
		if abs(key.x-center.x)>1 or abs(key.y-center.y)>1:
			var body=resident[key]
			remove_child(body)
			body.queue_free()
			resident.erase(key)
			data_cache.erase(key)
	for key in prepared:
		if not install(key,prepared[key]):return false
	last_cell=center
	return true
