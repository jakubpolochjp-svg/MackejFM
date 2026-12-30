extends Node3D
# A tile includes its last row and column so adjacent collision cells share samples.
const SIZE=Vector2(32,24)
var resident={}
var core:PackedFloat32Array
var outer:PackedFloat32Array
var center=Vector2i(-999,-999)

func follow(p):
	var cell=Vector2i(((Vector2(p.x,p.z)+Vector2(1070,1040))/SIZE).floor())
	if cell==center:return
	center=cell
	for key in resident.keys():
		if abs(key.x-cell.x)>2 or abs(key.y-cell.y)>2:
			resident[key].queue_free()
			resident.erase(key)
	for x in range(maxi(0,cell.x-1),mini(200,cell.x+2)):
		for z in range(maxi(-32,cell.y-1),mini(128,cell.y+2)):
			var key=Vector2i(x,z)
			if not resident.has(key):install(key)

func install(key):
	var inner=key.x<64 and key.y>=0 and key.y<84
	var samples=core if inner else outer
	var stride=2049 if inner else 3201
	var width=32 if inner else 16
	var depth=24 if inner else 12
	var data=PackedFloat32Array()
	for row in depth+1:
		var offset=(key.y*depth+row+(0 if inner else 384))*stride+key.x*width
		data.append_array(samples.slice(offset,offset+width+1))
	if not inner:
		for i in data.size():data[i]*=.5
	var map=HeightMapShape3D.new()
	map.map_width=width+1
	map.map_depth=depth+1
	map.map_data=data
	var body=StaticBody3D.new()
	var shape=CollisionShape3D.new()
	shape.shape=map
	if not inner:shape.scale=Vector3.ONE*2
	body.position=Vector3(-1054+key.x*32,0,-1028+key.y*24)
	body.add_child(shape)
	add_child(body)
	resident[key]=body
