extends SceneTree

func _init():
	var lib=preload("res://assets.gd").new()
	var train=preload("res://rail_service.gd").new()
	train.initialize(lib)
	assert(train.route.size()==5630)
	assert(is_equal_approx(train.stations[1]-train.stations[0],5282.3445))
	var h=FileAccess.get_file_as_bytes("res://world/outer.fm").decompress(1921*3201*4,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	var core=FileAccess.get_file_as_bytes("res://world/region.fm").decompress(2049*2017*4,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	for x in 1025:assert(h[384*3201+x]==core[x*2])
	for x in 1025:assert(h[1392*3201+x]==core[2016*2049+x*2])
	for z in 1009:assert(h[(z+384)*3201+1024]==core[z*2*2049+2048])
	for i in range(1,train.route.size()):
		var d=train.route[i]-train.route[i-1]
		assert(d.is_finite() and absf(d.y)<.043 and d.length()<1.01)
	var count=0
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/suburbs.fm")):
		assert(FileAccess.file_exists("res://world/"+row[0]+".fm"))
		count+=row[1].size()
	assert(count==6447)
	for car in train.coaches:
		assert(car.mesh.get_surface_count()>=2)
		print("Unit ",car.mesh.get_aabb())
	train.free()
	print("PASS railway grade, stops, district seams and ",count," footprints")
	quit()
