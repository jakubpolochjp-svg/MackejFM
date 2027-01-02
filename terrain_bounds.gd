extends RefCounted

var heights:PackedFloat32Array

func _init(source:String,data:PackedByteArray,count:int):
	var path="res://world/"+source+"_bounds.fm"
	if not FileAccess.file_exists(path):return
	var table=FileAccess.get_file_as_bytes(path)
	if table.size()!=32+8*count:return
	var hash=HashingContext.new()
	hash.start(HashingContext.HASH_SHA256)
	hash.update(data)
	if hash.finish()==table.slice(0,32):heights=table.slice(32).to_float32_array()

func box(index:int)->AABB:
	if heights.is_empty():return AABB(Vector3(0,-100,0),Vector3(128,200,96))
	var lo=heights[2*index]
	return AABB(Vector3(0,lo,0),Vector3(128,heights[2*index+1]-lo,96))
