extends SceneTree

func _init():
	var lib=preload("res://assets.gd").new()
	var land=preload("res://district_land.gd").new()
	var heights=land.initialize(lib)
	assert(heights.size()==2049*2017 and land.tiles.size()==294)
	assert(land.network.get_size()==Vector2i(4096,4032))
	var core=FileAccess.get_file_as_bytes("res://world/height.fm").to_float32_array()
	for z in 577:
		for x in 897:
			assert(heights[(672+z)*2049+896+x]==core[z*897+x])
	land.free()
	var ids={}
	var parts={}
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/houses.fm")):
		ids[row[0]]=true
	assert(ids.size()==152)
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/blocks.fm")):
		assert(lib.mesh(row[0]).get_surface_count()>0)
		for id in row[1]:
			assert(not ids.has(id),id)
			parts[id]=parts.get(id,0)+1
	assert(parts.size()==2639)
	for id in parts:
		assert(parts[id]==(2 if id in ["BU.29275901","BU.29274818","BU.30924010"] else 1))
	print("PASS district terrain, network, building IDs ",ids.size()+parts.size())
	quit()
